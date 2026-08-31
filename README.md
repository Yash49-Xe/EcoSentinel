# 🛰️ EcoSentinel

**Automated B2G Geospatial Intelligence Platform for Environmental Monitoring**

EcoSentinel is a full-stack environmental incident monitoring dashboard that combines satellite imagery analysis with real-time alert dispatch. It provides forest officers and environmental agencies with actionable intelligence—detecting wildfires, deforestation, and water contamination events, checking overlap with protected reserves, and dispatching CAP-formatted SMS alerts.

![React](https://img.shields.io/badge/React-18.3-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9-199900?logo=leaflet&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗺️ **Interactive GIS Map** | Leaflet-based map with optical/SAR imagery layers and protected zone boundaries |
| 🔥 **Incident Tracking** | Real-time monitoring of fires, deforestation, and contamination events |
| 📡 **Satellite Pipeline** | NDVI/NBR computation from Sentinel-2 & SAR change detection |
| ⚠️ **Protected Zone Analysis** | Geometric overlap detection with Shapely against forest reserves |
| 📲 **CAP Alert Dispatch** | SMS alerts via Fast2SMS/Twilio with Common Alerting Protocol formatting |
| 🎛️ **Layer Controls** | Toggle optical, SAR, and protected boundary overlays |
| 🔍 **Severity Filtering** | Filter incidents by severity (Critical/Warning/Low) and district |

---

## 🏗️ Architecture

```
EcoSentinel/
├── src/                    # React + Vite frontend
│   ├── components/
│   │   ├── Header.jsx          # Top navigation bar
│   │   ├── IncidentSidebar.jsx # Left panel with filters & cards
│   │   ├── IncidentCard.jsx    # Individual incident display
│   │   ├── MapView.jsx         # Leaflet map component
│   │   ├── LayerToggle.jsx     # Imagery layer controls
│   │   ├── DispatchModal.jsx   # Alert dispatch form
│   │   └── Toast.jsx           # Notification component
│   ├── data/                   # Static incident data
│   ├── App.jsx                 # Root component & state management
│   └── main.jsx                # Entry point
│
├── backend/                # FastAPI backend
│   ├── main.py                 # App factory, CORS, routers
│   ├── models/                 # Pydantic schemas (Incident, Alert)
│   ├── routers/
│   │   ├── incidents.py        # GET /incidents, overlap analysis
│   │   └── alerts.py           # POST /alerts/dispatch
│   ├── services/
│   │   ├── geo_service.py      # Shapely-based geometry analysis
│   │   └── sms_service.py      # SMS dispatch (Fast2SMS / Twilio / Mock)
│   └── data/                   # GeoJSON reserves & seed data
│
└── notebooks/              # Data science pipeline
    └── ecosentinel_pipeline.py # Sentinel-2 NDVI/NBR & SAR processing
```

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** ≥ 18 & npm
- **Python** ≥ 3.10

### 1. Frontend

```bash
# Install dependencies
npm install

# Start Vite dev server (http://localhost:5173)
npm run dev
```

### 2. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env       # Edit .env with real API keys if needed

# Start API server (http://localhost:8000)
uvicorn main:app --reload --port 8000
```

### 3. API Docs

Once the backend is running, explore the interactive docs:

- **Swagger UI** → [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc** → [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🔧 Environment Variables

Copy `backend/.env.example` → `backend/.env` and configure:

| Variable | Default | Description |
|---|---|---|
| `SMS_PROVIDER` | `mock` | `mock` · `fast2sms` · `twilio` |
| `FAST2SMS_API_KEY` | — | Fast2SMS API key |
| `TWILIO_ACCOUNT_SID` | — | Twilio account SID |
| `TWILIO_AUTH_TOKEN` | — | Twilio auth token |
| `TWILIO_FROM_NUMBER` | — | Twilio sender number |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## 🛠️ Tech Stack

**Frontend**
- React 18 + Vite 5
- Leaflet + React-Leaflet (GIS mapping)
- Tailwind CSS 3 (styling)
- Lucide React (icons)

**Backend**
- FastAPI (async REST API)
- Shapely (geometric analysis)
- Pydantic v2 (data validation)
- httpx (async HTTP client for SMS APIs)

**Data Science**
- Sentinel-2 multispectral imagery (NDVI, NBR indices)
- SAR change detection pipeline

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  Built with 🌿 for environmental protection
</p>
