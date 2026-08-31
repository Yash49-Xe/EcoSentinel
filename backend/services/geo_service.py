"""
Geospatial service — Shapely-powered polygon intersection.

Simulates the queries that would run against PostGIS in production:
    SELECT
        ST_Intersects(incident_geom, reserve_geom) AS intersects,
        ST_Area(ST_Intersection(incident_geom, reserve_geom)::geography) / 10000 AS overlap_ha
    FROM protected_reserves
    WHERE ST_Intersects(incident_geom, reserve_geom);
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from shapely.geometry import shape, Polygon, mapping
from shapely.ops import unary_union

from data.mock_db import PROTECTED_RESERVES
from models.incident import GeoJSONGeometry, ReserveOverlap, OverlapResponse

log = logging.getLogger(__name__)

# Approximate conversion: 1 degree² ≈ 12,321 km² at ~25°N latitude
# 1 km² = 100 ha  →  1 degree² ≈ 1,232,100 ha
_DEG2_TO_HA = 1_232_100.0


def _degrees_sq_to_hectares(area_deg: float) -> float:
    """Convert Shapely's CRS-84 area (degree²) to hectares."""
    return round(area_deg * _DEG2_TO_HA, 4)


def _compute_audit_risk_score(
    incident_area_ha: float,
    total_overlap_ha: float,
    severity: str | None,
) -> int:
    """
    Heuristic audit risk score (1–100):
      - Base from severity: Critical=60, Warning=35, Low=15
      - +30 pts if any overlap exists
      - +10 pts proportional to overlap fraction (capped at 10)
    """
    base = {"Critical": 60, "Warning": 35, "Low": 15}.get(severity or "Low", 20)

    if total_overlap_ha <= 0 or incident_area_ha <= 0:
        return min(base, 100)

    overlap_frac = min(total_overlap_ha / incident_area_ha, 1.0)
    score = base + 30 + int(overlap_frac * 10)
    return min(score, 100)


def verify_overlap(
    geometry: GeoJSONGeometry,
    incident_id: str | None = None,
    severity: str | None = None,
    incident_area_ha: float | None = None,
) -> OverlapResponse:
    """
    Check if `geometry` intersects any protected reserve polygon.
    Returns full overlap analysis.
    """
    try:
        incident_shape = shape({"type": geometry.type, "coordinates": geometry.coordinates})
    except Exception as exc:
        log.error("Invalid incident geometry: %s", exc)
        raise ValueError(f"Could not parse incident geometry: {exc}") from exc

    if not incident_shape.is_valid:
        incident_shape = incident_shape.buffer(0)   # attempt auto-repair

    overlapping: list[ReserveOverlap] = []
    incident_area = incident_area_ha or _degrees_sq_to_hectares(incident_shape.area)

    for reserve in PROTECTED_RESERVES:
        try:
            reserve_shape = shape({
                "type": "Polygon",
                "coordinates": reserve["coordinates"],
            })
        except Exception:
            log.warning("Skipping malformed reserve: %s", reserve.get("name"))
            continue

        if not incident_shape.intersects(reserve_shape):
            continue

        intersection = incident_shape.intersection(reserve_shape)
        overlap_ha = _degrees_sq_to_hectares(intersection.area)
        overlap_pct = round((intersection.area / incident_shape.area) * 100, 2) if incident_shape.area > 0 else 0.0

        log.info(
            "Overlap detected: %s ∩ %s = %.2f ha (%.1f%%)",
            incident_id, reserve["name"], overlap_ha, overlap_pct,
        )

        overlapping.append(ReserveOverlap(
            reserve_name=reserve["name"],
            sector=reserve["sector"],
            overlap_area_hectares=overlap_ha,
            overlap_percentage=overlap_pct,
        ))

    total_overlap = round(sum(r.overlap_area_hectares for r in overlapping), 4)
    is_violating = len(overlapping) > 0
    risk_score = _compute_audit_risk_score(incident_area, total_overlap, severity)

    if risk_score >= 80:
        risk_label = "CRITICAL"
    elif risk_score >= 55:
        risk_label = "HIGH"
    elif risk_score >= 30:
        risk_label = "MEDIUM"
    else:
        risk_label = "LOW"

    message = (
        f"Incident intersects {len(overlapping)} protected reserve(s). "
        f"Total overlap: {total_overlap} ha. Audit risk: {risk_label}."
        if is_violating
        else "No intersection with any registered protected reserve polygon."
    )

    return OverlapResponse(
        incident_id=incident_id,
        is_violating_protected_zone=is_violating,
        total_overlap_area_hectares=total_overlap,
        overlapping_reserves=overlapping,
        audit_risk_score=risk_score,
        risk_label=risk_label,
        message=message,
    )
