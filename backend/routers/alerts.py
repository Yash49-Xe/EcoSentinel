"""
Router: /api/alerts

Endpoints:
  POST /api/alerts/dispatch  — format CAP SMS and dispatch to officer
  GET  /api/alerts/log       — retrieve audit log of all dispatched alerts
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from models.alert import AlertDispatchRequest, AlertDispatchResponse, DispatchLogEntry
from services.sms_service import dispatch_alert, get_dispatch_log

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


# ── POST /api/alerts/dispatch ─────────────────────────────────────────────────

@router.post(
    "/dispatch",
    response_model=AlertDispatchResponse,
    status_code=200,
    summary="Dispatch a CAP-formatted SMS alert to a field officer",
)
def dispatch(body: AlertDispatchRequest):
    """
    Formats a standardized CAP (Common Alerting Protocol) SMS and dispatches it
    to the specified officer.

    **CAP message template:**
    ```
    CRITICAL ALERT [EcoSentinel]: Unauthorized {type} detected at
    Lat: {lat}, Lon: {lon} ({acreage} ha) in Protected Sector {sector}.
    Attn: {officer_name}. Action required within 2 hours.
    Ref: {incident_id} | {timestamp}
    ```

    Set `SMS_PROVIDER=fast2sms` or `SMS_PROVIDER=twilio` in `.env` for live dispatch.
    Defaults to `mock` mode which logs to console.
    """
    try:
        return dispatch_alert(body)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        log.exception("Unexpected dispatch error")
        raise HTTPException(status_code=500, detail="Alert dispatch failed.") from exc


# ── GET /api/alerts/log ───────────────────────────────────────────────────────

@router.get(
    "/log",
    response_model=list[DispatchLogEntry],
    summary="Retrieve the audit log of all dispatched alerts",
)
def alert_log():
    """Returns all dispatch events recorded since server start (newest first)."""
    return get_dispatch_log()
