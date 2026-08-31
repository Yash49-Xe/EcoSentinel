"""
SMS dispatch service.

Supports three modes controlled by SMS_PROVIDER env var:
  - "mock"     → logs the CAP message, returns simulated success (default)
  - "fast2sms" → calls Fast2SMS DLT/bulk API
  - "twilio"   → calls Twilio Messages API

The CAP message format follows OASIS CAP 1.2 SMS conventions used by
NDMA India for B2G (Business-to-Government) alerting workflows.
"""
from __future__ import annotations

import logging
import os
import uuid
from datetime import datetime, timezone

import httpx

from data.mock_db import MOCK_INCIDENTS
from models.alert import AlertDispatchRequest, AlertDispatchResponse, DispatchLogEntry

log = logging.getLogger(__name__)

# ── In-memory audit log (replace with DB in production) ──────────────────────
_dispatch_log: list[DispatchLogEntry] = []


def _build_cap_message(incident: dict, officer_name: str) -> str:
    """
    Format a standardized CAP (Common Alerting Protocol) SMS payload.
    Matches NDMA India SMS template structure for B2G alerts.
    """
    lat, lon = incident["center"]
    acreage   = incident["area_hectares"]
    sector    = incident["sector"]
    inc_type  = incident["incident_type"].upper()

    return (
        f"CRITICAL ALERT [EcoSentinel]: Unauthorized {inc_type} detected at "
        f"Lat: {lat:.4f}, Lon: {lon:.4f} ({acreage} ha) in Protected Sector {sector}. "
        f"Attn: {officer_name}. Action required within 2 hours. "
        f"Ref: {incident['id']} | {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}"
    )


def _send_mock(cap_message: str, phone: str) -> dict:
    """Simulate SMS dispatch — logs to console and returns mock payload."""
    log.info("[MOCK SMS] → %s | %s", phone, cap_message)
    return {
        "status": "simulated",
        "message_id": f"MOCK-{uuid.uuid4().hex[:8].upper()}",
        "provider": "mock",
        "note": "Set SMS_PROVIDER=fast2sms or twilio in .env for live dispatch.",
    }


def _send_fast2sms(cap_message: str, phone: str) -> dict:
    """Call Fast2SMS bulk API (requires FAST2SMS_API_KEY in env)."""
    api_key = os.getenv("FAST2SMS_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        log.warning("Fast2SMS API key not set — falling back to mock.")
        return _send_mock(cap_message, phone)

    url = "https://www.fast2sms.com/dev/bulkV2"
    payload = {
        "route": "q",                    # transactional route
        "message": cap_message,
        "language": "english",
        "flash": 0,
        "numbers": phone.lstrip("+91"),  # Fast2SMS expects 10-digit number
    }
    headers = {"authorization": api_key, "Content-Type": "application/json"}

    try:
        resp = httpx.post(url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        return {"status": "sent", "provider": "fast2sms", **resp.json()}
    except httpx.HTTPStatusError as exc:
        log.error("Fast2SMS API error: %s", exc)
        return {"status": "failed", "provider": "fast2sms", "error": str(exc)}


def _send_twilio(cap_message: str, phone: str) -> dict:
    """Call Twilio Messages API (requires TWILIO_* env vars)."""
    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    auth_token  = os.getenv("TWILIO_AUTH_TOKEN", "")
    from_number = os.getenv("TWILIO_FROM_NUMBER", "")

    if not all([account_sid, auth_token, from_number]):
        log.warning("Twilio credentials incomplete — falling back to mock.")
        return _send_mock(cap_message, phone)

    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
    try:
        resp = httpx.post(
            url,
            data={"Body": cap_message, "From": from_number, "To": phone},
            auth=(account_sid, auth_token),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return {"status": "sent", "provider": "twilio", "sid": data.get("sid")}
    except httpx.HTTPStatusError as exc:
        log.error("Twilio API error: %s", exc)
        return {"status": "failed", "provider": "twilio", "error": str(exc)}


def dispatch_alert(req: AlertDispatchRequest) -> AlertDispatchResponse:
    """
    Main dispatch entry point.
    1. Look up incident by ID.
    2. Build CAP message.
    3. Route to correct SMS provider.
    4. Log and return response.
    """
    # Look up incident
    incident = next((i for i in MOCK_INCIDENTS if i["id"] == req.incident_id), None)
    if incident is None:
        raise ValueError(f"Incident '{req.incident_id}' not found.")

    cap_message = _build_cap_message(incident, req.officer_name)

    provider = os.getenv("SMS_PROVIDER", "mock").lower()
    if provider == "fast2sms":
        provider_resp = _send_fast2sms(cap_message, req.officer_phone_number)
    elif provider == "twilio":
        provider_resp = _send_twilio(cap_message, req.officer_phone_number)
    else:
        provider_resp = _send_mock(cap_message, req.officer_phone_number)

    dispatch_id   = str(uuid.uuid4())
    dispatched_at = datetime.now(timezone.utc).isoformat()

    # Persist to in-memory audit log
    log_entry = DispatchLogEntry(
        dispatch_id=dispatch_id,
        incident_id=req.incident_id,
        officer_name=req.officer_name,
        officer_phone_number=req.officer_phone_number,
        cap_message=cap_message,
        dispatched_at=dispatched_at,
        provider=provider_resp.get("provider", provider),
        status=provider_resp.get("status", "simulated"),
    )
    _dispatch_log.append(log_entry)
    log.info("Alert dispatched: dispatch_id=%s incident=%s", dispatch_id, req.incident_id)

    return AlertDispatchResponse(
        success=provider_resp.get("status") != "failed",
        dispatch_id=dispatch_id,
        incident_id=req.incident_id,
        officer_name=req.officer_name,
        officer_phone_number=req.officer_phone_number,
        cap_message=cap_message,
        dispatched_at=dispatched_at,
        provider=provider_resp.get("provider", provider),
        provider_response=provider_resp,
    )


def get_dispatch_log() -> list[DispatchLogEntry]:
    """Return the in-memory audit log (all dispatched alerts)."""
    return list(reversed(_dispatch_log))   # newest first
