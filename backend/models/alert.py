"""Pydantic models for alert dispatch request/response schemas."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class AlertDispatchRequest(BaseModel):
    incident_id: str
    officer_phone_number: str = Field(
        ...,
        description="E.164 format preferred, e.g. +919876543210",
        examples=["+919876543210"],
    )
    officer_name: str = Field(..., min_length=2)


class AlertDispatchResponse(BaseModel):
    success: bool
    dispatch_id: str                # UUID for audit log reference
    incident_id: str
    officer_name: str
    officer_phone_number: str
    cap_message: str                # Full CAP-formatted SMS payload
    dispatched_at: str              # ISO-8601 timestamp
    provider: str                   # "mock" | "fast2sms" | "twilio"
    provider_response: dict         # Raw provider response or mock payload


class DispatchLogEntry(BaseModel):
    dispatch_id: str
    incident_id: str
    officer_name: str
    officer_phone_number: str
    cap_message: str
    dispatched_at: str
    provider: str
    status: Literal["sent", "failed", "simulated"]
