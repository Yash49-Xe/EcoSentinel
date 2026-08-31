"""
Router: /api/incidents

Endpoints:
  GET  /api/incidents                — list all incidents as GeoJSON FeatureCollection
  GET  /api/incidents/{incident_id}  — single incident
  POST /api/incidents/verify-overlap — Shapely ST_Intersects check
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from data.mock_db import MOCK_INCIDENTS
from models.incident import (
    GeoJSONGeometry,
    IncidentFeature,
    IncidentFeatureCollection,
    IncidentProperties,
    OverlapRequest,
    OverlapResponse,
)
from services.geo_service import verify_overlap

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/incidents", tags=["Incidents"])


def _incident_to_feature(inc: dict) -> IncidentFeature:
    return IncidentFeature(
        geometry=GeoJSONGeometry(type="Polygon", coordinates=inc["coordinates"]),
        properties=IncidentProperties(
            id=inc["id"],
            title=inc["title"],
            district=inc["district"],
            severity=inc["severity"],
            incident_type=inc["incident_type"],
            detection_timestamp=inc["detection_timestamp"],
            area_hectares=inc["area_hectares"],
            confidence=inc["confidence"],
            center=inc["center"],
            biomass_loss_co2eq=inc["biomass_loss_co2eq"],
            audit_status=inc["audit_status"],
            detected_by=inc["detected_by"],
            sector=inc["sector"],
        ),
    )


# ── GET /api/incidents ────────────────────────────────────────────────────────

@router.get(
    "",
    response_model=IncidentFeatureCollection,
    summary="List all detected environmental incidents",
)
def list_incidents(
    severity: Literal["Critical", "Warning", "Low"] | None = Query(
        None, description="Filter by severity level"
    ),
    district: str | None = Query(None, description="Filter by district name"),
):
    """
    Returns a GeoJSON FeatureCollection of all detected environmental anomalies.
    Optionally filter by `severity` or `district` query params.
    """
    incidents = MOCK_INCIDENTS

    if severity:
        incidents = [i for i in incidents if i["severity"] == severity]
    if district:
        incidents = [i for i in incidents if i["district"].lower() == district.lower()]

    features = [_incident_to_feature(i) for i in incidents]

    return IncidentFeatureCollection(
        features=features,
        total=len(features),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )


# ── GET /api/incidents/{id} ───────────────────────────────────────────────────

@router.get(
    "/{incident_id}",
    response_model=IncidentFeature,
    summary="Get a single incident by ID",
)
def get_incident(incident_id: str):
    incident = next((i for i in MOCK_INCIDENTS if i["id"] == incident_id), None)
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")
    return _incident_to_feature(incident)


# ── POST /api/incidents/verify-overlap ────────────────────────────────────────

@router.post(
    "/verify-overlap",
    response_model=OverlapResponse,
    summary="Check if an incident polygon intersects any protected reserve",
)
def check_overlap(body: OverlapRequest):
    """
    Accepts a GeoJSON Polygon geometry and runs a Shapely-based intersection
    check against all registered protected reserve polygons (simulating
    PostGIS `ST_Intersects` + `ST_Intersection` queries).

    Returns:
    - `is_violating_protected_zone` — bool
    - `total_overlap_area_hectares` — float
    - `audit_risk_score` — 1-100 heuristic score
    - `risk_label` — LOW / MEDIUM / HIGH / CRITICAL
    - `overlapping_reserves` — list of matched reserves with per-reserve overlap
    """
    # If incident_id is provided, pull severity & area from DB for better scoring
    severity, area_ha = None, None
    if body.incident_id:
        inc = next((i for i in MOCK_INCIDENTS if i["id"] == body.incident_id), None)
        if inc:
            severity = inc["severity"]
            area_ha  = inc["area_hectares"]

    try:
        return verify_overlap(
            geometry=body.geometry,
            incident_id=body.incident_id,
            severity=severity,
            incident_area_ha=area_ha,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
