"""
Mock incident database — mirrors the React frontend GeoJSON data.
In production this would be a PostGIS / TimescaleDB query.
"""
from datetime import datetime, timezone

MOCK_INCIDENTS: list[dict] = [
    {
        "id": "INC-2026-0847",
        "title": "Active Jhum Burn",
        "district": "West Khasi Hills",
        "severity": "Critical",
        "incident_type": "Active Fire",
        "detection_timestamp": "2026-08-24T06:32:00Z",
        "area_hectares": 234.7,
        "confidence": 94,
        "center": [25.52, 91.28],
        "biomass_loss_co2eq": 187.4,
        "audit_status": "Pending Verification",
        "detected_by": "Sentinel-2 + MODIS",
        "sector": "NE-MG-04",
        "coordinates": [[
            [91.265, 25.505], [91.285, 25.502], [91.298, 25.515],
            [91.295, 25.535], [91.278, 25.540], [91.261, 25.530],
            [91.255, 25.518], [91.265, 25.505],
        ]],
    },
    {
        "id": "INC-2026-0851",
        "title": "Canopy Loss Detection",
        "district": "Dima Hasao",
        "severity": "Warning",
        "incident_type": "Canopy Disturbance",
        "detection_timestamp": "2026-08-24T05:18:00Z",
        "area_hectares": 89.3,
        "confidence": 87,
        "center": [25.10, 93.05],
        "biomass_loss_co2eq": 71.4,
        "audit_status": "Under Investigation",
        "detected_by": "Sentinel-1 SAR",
        "sector": "NE-AS-07",
        "coordinates": [[
            [93.035, 25.090], [93.060, 25.088], [93.068, 25.105],
            [93.062, 25.118], [93.042, 25.115], [93.030, 25.103],
            [93.035, 25.090],
        ]],
    },
    {
        "id": "INC-2026-0839",
        "title": "River Encroachment Zone",
        "district": "Cachar",
        "severity": "Warning",
        "incident_type": "Canopy Disturbance",
        "detection_timestamp": "2026-08-23T22:45:00Z",
        "area_hectares": 156.2,
        "confidence": 79,
        "center": [24.75, 92.85],
        "biomass_loss_co2eq": 124.9,
        "audit_status": "Audit Scheduled",
        "detected_by": "LISS-IV + Sentinel-2",
        "sector": "NE-AS-12",
        "coordinates": [[
            [92.830, 24.738], [92.858, 24.735], [92.870, 24.752],
            [92.865, 24.768], [92.845, 24.772], [92.828, 24.760],
            [92.820, 24.748], [92.830, 24.738],
        ]],
    },
    {
        "id": "INC-2026-0862",
        "title": "Industrial Effluent Plume",
        "district": "Jorhat",
        "severity": "Low",
        "incident_type": "Water Contamination",
        "detection_timestamp": "2026-08-23T18:10:00Z",
        "area_hectares": 42.1,
        "confidence": 71,
        "center": [26.75, 94.20],
        "biomass_loss_co2eq": 33.7,
        "audit_status": "Verified",
        "detected_by": "Sentinel-2 Band 4",
        "sector": "NE-AS-03",
        "coordinates": [[
            [94.185, 26.740], [94.210, 26.738], [94.218, 26.752],
            [94.212, 26.762], [94.195, 26.763], [94.182, 26.753],
            [94.185, 26.740],
        ]],
    },
    {
        "id": "INC-2026-0855",
        "title": "Deforestation Alert",
        "district": "East Garo Hills",
        "severity": "Critical",
        "incident_type": "Active Fire",
        "detection_timestamp": "2026-08-24T07:55:00Z",
        "area_hectares": 312.8,
        "confidence": 96,
        "center": [25.28, 90.70],
        "biomass_loss_co2eq": 250.2,
        "audit_status": "Critical — Immediate Action",
        "detected_by": "VIIRS + Sentinel-1",
        "sector": "NE-MG-01",
        "coordinates": [[
            [90.678, 25.265], [90.710, 25.262], [90.725, 25.280],
            [90.720, 25.300], [90.700, 25.305], [90.678, 25.295],
            [90.668, 25.280], [90.678, 25.265],
        ]],
    },
]

# ── Protected Reserve Polygons (simulates PostGIS table) ──────────────────────
# Each entry represents one notified protected/reserve forest polygon.
PROTECTED_RESERVES: list[dict] = [
    {
        "name": "Nongkhyllem Wildlife Sanctuary Buffer Zone",
        "sector": "NE-MG-04",
        "authority": "Meghalaya Forest Department",
        "schedule": "Schedule-I",
        "coordinates": [[
            [91.15, 25.90], [91.45, 25.88], [91.55, 25.75],
            [91.50, 25.60], [91.38, 25.55], [91.20, 25.58],
            [91.10, 25.68], [91.08, 25.78], [91.15, 25.90],
        ]],
    },
    {
        "name": "Balpakram National Park Buffer",
        "sector": "NE-MG-01",
        "authority": "Meghalaya Forest Department",
        "schedule": "Schedule-I",
        "coordinates": [[
            [90.60, 25.22], [90.75, 25.20], [90.82, 25.32],
            [90.78, 25.42], [90.62, 25.44], [90.53, 25.33],
            [90.60, 25.22],
        ]],
    },
    {
        "name": "Dibru-Saikhowa National Park Buffer",
        "sector": "NE-AS-03",
        "authority": "Assam Forest Department",
        "schedule": "Schedule-II",
        "coordinates": [[
            [94.90, 27.60], [95.10, 27.58], [95.15, 27.72],
            [95.08, 27.80], [94.88, 27.78], [94.82, 27.65],
            [94.90, 27.60],
        ]],
    },
]
