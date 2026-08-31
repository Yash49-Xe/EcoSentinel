"""Pydantic models for incident-related request/response schemas."""
from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


# ── GeoJSON primitives ────────────────────────────────────────────────────────

class GeoJSONGeometry(BaseModel):
    type: Literal["Polygon", "MultiPolygon"]
    coordinates: list[Any]  # flexible — validated by Shapely downstream


class GeoJSONFeature(BaseModel):
    type: Literal["Feature"] = "Feature"
    geometry: GeoJSONGeometry
    properties: dict[str, Any] = Field(default_factory=dict)


class GeoJSONFeatureCollection(BaseModel):
    type: Literal["FeatureCollection"] = "FeatureCollection"
    features: list[GeoJSONFeature]


# ── Incident response schema ──────────────────────────────────────────────────

class IncidentProperties(BaseModel):
    id: str
    title: str
    district: str
    severity: Literal["Critical", "Warning", "Low"]
    incident_type: str
    detection_timestamp: str
    area_hectares: float
    confidence: int = Field(ge=0, le=100)
    center: list[float]         # [lat, lon]
    biomass_loss_co2eq: float
    audit_status: str
    detected_by: str
    sector: str


class IncidentFeature(BaseModel):
    type: Literal["Feature"] = "Feature"
    geometry: GeoJSONGeometry
    properties: IncidentProperties


class IncidentFeatureCollection(BaseModel):
    type: Literal["FeatureCollection"] = "FeatureCollection"
    features: list[IncidentFeature]
    total: int
    generated_at: str


# ── Overlap verification ──────────────────────────────────────────────────────

class OverlapRequest(BaseModel):
    """
    Client sends either a raw Polygon geometry or a full GeoJSON Feature.
    incident_id is optional — used to look up extra metadata for the response.
    """
    incident_id: str | None = None
    geometry: GeoJSONGeometry


class ReserveOverlap(BaseModel):
    reserve_name: str
    sector: str
    overlap_area_hectares: float
    overlap_percentage: float


class OverlapResponse(BaseModel):
    incident_id: str | None
    is_violating_protected_zone: bool
    total_overlap_area_hectares: float
    overlapping_reserves: list[ReserveOverlap]
    audit_risk_score: int = Field(ge=0, le=100)
    risk_label: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    message: str
