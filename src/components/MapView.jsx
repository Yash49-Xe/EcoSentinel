import { useEffect } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap, ZoomControl } from 'react-leaflet';
import { PROTECTED_FOREST, SEVERITY_COLORS } from '../data/incidents';

// ── Map centering controller ──────────────────────────────────────────────────
function FlyTo({ center, zoom }) {
  const map = useMap();
  useEffect(() => {
    if (center) map.flyTo(center, zoom ?? 13, { duration: 1.5, easeLinearity: 0.25 });
  }, [center, zoom, map]);
  return null;
}

// ── Popup HTML builders ───────────────────────────────────────────────────────
function incidentPopupHtml(p) {
  const color = SEVERITY_COLORS[p.severity]?.hex ?? '#9ca3af';
  return `
    <div style="font-family:'JetBrains Mono',monospace;min-width:230px;">
      <div style="display:flex;align-items:center;gap:6px;margin-bottom:10px;">
        <span style="width:8px;height:8px;border-radius:50%;background:${color};display:inline-block;flex-shrink:0;"></span>
        <strong style="color:${color};font-size:13px;">${p.title}</strong>
      </div>
      <table style="width:100%;font-size:11px;border-collapse:collapse;color:#e5e7eb;">
        <tr><td style="color:#6b7280;padding:2px 0;padding-right:10px;">ID</td><td>${p.id}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">District</td><td>${p.district}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Severity</td><td style="color:${color};">${p.severity}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Coords</td><td>${p.center[0].toFixed(4)}°N, ${p.center[1].toFixed(4)}°E</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Area</td><td>${p.area} ha</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Biomass Loss</td><td style="color:#f9a8d4;">${p.biomassLoss}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Audit</td><td>${p.auditStatus}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Confidence</td><td style="color:#34d399;">${p.confidence}%</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Source</td><td>${p.detectedBy}</td></tr>
      </table>
    </div>`;
}

function protectedPopupHtml(p) {
  return `
    <div style="font-family:'JetBrains Mono',monospace;min-width:210px;">
      <strong style="color:#10b981;font-size:13px;">🌿 ${p.name}</strong>
      <table style="width:100%;font-size:11px;border-collapse:collapse;color:#e5e7eb;margin-top:8px;">
        <tr><td style="color:#6b7280;padding:2px 0;padding-right:10px;">Area</td><td>${p.area}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Status</td><td style="color:#10b981;">${p.status}</td></tr>
        <tr><td style="color:#6b7280;padding:2px 0;">Authority</td><td>${p.authority}</td></tr>
      </table>
    </div>`;
}

// ── Main MapView ──────────────────────────────────────────────────────────────
const CENTER = [25.5, 92.0];

export default function MapView({ incidents, selectedIncident, activeLayers }) {
  const incidentFeatures = incidents.map(inc => ({
    type: 'Feature',
    properties: {
      id: inc.id, title: inc.title, district: inc.district,
      severity: inc.severity, area: inc.area, confidence: inc.confidence,
      center: inc.center, biomassLoss: inc.biomassLoss,
      auditStatus: inc.auditStatus, detectedBy: inc.detectedBy,
    },
    geometry: { type: 'Polygon', coordinates: inc.coordinates },
  }));

  return (
    <div style={{ height: '100%', width: '100%' }}>
    <MapContainer
      center={CENTER}
      zoom={8}
      scrollWheelZoom={true}
      zoomControl={false}
      style={{ height: '100%', width: '100%' }}
    >

      {/* Satellite basemap (always on unless SAR only) */}
      {activeLayers.optical && (
        <TileLayer
          url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
          attribution='Tiles &copy; Esri &mdash; Esri, i-cubed, USDA'
          maxZoom={19}
        />
      )}

      {/* SAR Radar layer (topo-style proxy) */}
      {activeLayers.sar && (
        <TileLayer
          url="https://tile.opentopomap.org/{z}/{x}/{y}.png"
          attribution='SAR Radar (simulated) &copy; OpenTopoMap'
          opacity={activeLayers.optical ? 0.45 : 0.9}
        />
      )}

      {/* Fallback basemap when both off */}
      {!activeLayers.optical && !activeLayers.sar && (
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          attribution='&copy; CartoDB'
        />
      )}

      {/* Protected Forest Boundary */}
      {activeLayers.protected && (
        <GeoJSON
          key="protected"
          data={PROTECTED_FOREST}
          style={{ color: '#10b981', weight: 2, opacity: 0.9, fillColor: '#10b981', fillOpacity: 0.12, dashArray: '8 5' }}
          onEachFeature={(feature, layer) => {
            layer.bindPopup(protectedPopupHtml(feature.properties));
            layer.on('mouseover', () => layer.setStyle({ fillOpacity: 0.22 }));
            layer.on('mouseout',  () => layer.setStyle({ fillOpacity: 0.12 }));
          }}
        />
      )}

      {/* Incident Polygons */}
      {incidentFeatures.map(feature => {
        const hex = SEVERITY_COLORS[feature.properties.severity]?.hex ?? '#6b7280';
        return (
          <GeoJSON
            key={feature.properties.id}
            data={feature}
            style={{ color: hex, weight: 2, opacity: 0.9, fillColor: hex, fillOpacity: 0.3 }}
            onEachFeature={(feat, layer) => {
              layer.bindPopup(incidentPopupHtml(feat.properties));
              layer.on('mouseover', () => layer.setStyle({ fillOpacity: 0.55, weight: 3 }));
              layer.on('mouseout',  () => layer.setStyle({ fillOpacity: 0.3, weight: 2 }));
            }}
          />
        );
      })}

      <ZoomControl position="topright" />
      {selectedIncident && <FlyTo center={selectedIncident.center} zoom={13} />}
    </MapContainer>
    </div>
  );
}
