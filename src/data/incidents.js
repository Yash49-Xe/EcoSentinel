// ─── Mock Incidents ────────────────────────────────────────────────────────────
export const DISTRICTS = [
  'All Districts',
  'West Khasi Hills',
  'Dima Hasao',
  'Cachar',
  'Jorhat',
  'East Garo Hills',
];

export const SEVERITIES = ['All', 'Critical', 'Warning', 'Low'];

export const INCIDENTS = [
  {
    id: 'INC-2026-0847',
    title: 'Active Jhum Burn',
    district: 'West Khasi Hills',
    severity: 'Critical',
    type: 'Active Fire',
    timestamp: '2026-08-24T06:32:00Z',
    area: 234.7,
    confidence: 94,
    center: [25.52, 91.28],
    biomassLoss: '187.4 t CO₂eq',
    auditStatus: 'Pending Verification',
    detectedBy: 'Sentinel-2 + MODIS',
    coordinates: [[
      [91.265, 25.505], [91.285, 25.502], [91.298, 25.515],
      [91.295, 25.535], [91.278, 25.540], [91.261, 25.530],
      [91.255, 25.518], [91.265, 25.505],
    ]],
  },
  {
    id: 'INC-2026-0851',
    title: 'Canopy Loss Detection',
    district: 'Dima Hasao',
    severity: 'Warning',
    type: 'Canopy Disturbance',
    timestamp: '2026-08-24T05:18:00Z',
    area: 89.3,
    confidence: 87,
    center: [25.10, 93.05],
    biomassLoss: '71.4 t CO₂eq',
    auditStatus: 'Under Investigation',
    detectedBy: 'Sentinel-1 SAR',
    coordinates: [[
      [93.035, 25.090], [93.060, 25.088], [93.068, 25.105],
      [93.062, 25.118], [93.042, 25.115], [93.030, 25.103],
      [93.035, 25.090],
    ]],
  },
  {
    id: 'INC-2026-0839',
    title: 'River Encroachment Zone',
    district: 'Cachar',
    severity: 'Warning',
    type: 'Canopy Disturbance',
    timestamp: '2026-08-23T22:45:00Z',
    area: 156.2,
    confidence: 79,
    center: [24.75, 92.85],
    biomassLoss: '124.9 t CO₂eq',
    auditStatus: 'Audit Scheduled',
    detectedBy: 'LISS-IV + Sentinel-2',
    coordinates: [[
      [92.830, 24.738], [92.858, 24.735], [92.870, 24.752],
      [92.865, 24.768], [92.845, 24.772], [92.828, 24.760],
      [92.820, 24.748], [92.830, 24.738],
    ]],
  },
  {
    id: 'INC-2026-0862',
    title: 'Industrial Effluent Plume',
    district: 'Jorhat',
    severity: 'Low',
    type: 'Water Contamination',
    timestamp: '2026-08-23T18:10:00Z',
    area: 42.1,
    confidence: 71,
    center: [26.75, 94.20],
    biomassLoss: '33.7 t CO₂eq',
    auditStatus: 'Verified',
    detectedBy: 'Sentinel-2 Band 4',
    coordinates: [[
      [94.185, 26.740], [94.210, 26.738], [94.218, 26.752],
      [94.212, 26.762], [94.195, 26.763], [94.182, 26.753],
      [94.185, 26.740],
    ]],
  },
  {
    id: 'INC-2026-0855',
    title: 'Deforestation Alert',
    district: 'East Garo Hills',
    severity: 'Critical',
    type: 'Active Fire',
    timestamp: '2026-08-24T07:55:00Z',
    area: 312.8,
    confidence: 96,
    center: [25.28, 90.70],
    biomassLoss: '250.2 t CO₂eq',
    auditStatus: 'Critical — Immediate Action',
    detectedBy: 'VIIRS + Sentinel-1',
    coordinates: [[
      [90.678, 25.265], [90.710, 25.262], [90.725, 25.280],
      [90.720, 25.300], [90.700, 25.305], [90.678, 25.295],
      [90.668, 25.280], [90.678, 25.265],
    ]],
  },
];

// ─── Protected Forest Boundary GeoJSON ────────────────────────────────────────
export const PROTECTED_FOREST = {
  type: 'Feature',
  properties: {
    name: 'Nongkhyllem Wildlife Sanctuary Buffer Zone',
    area: '29,000 ha',
    status: 'Protected — Schedule I',
    authority: 'Meghalaya Forest Department',
  },
  geometry: {
    type: 'Polygon',
    coordinates: [[
      [91.15, 25.90], [91.45, 25.88], [91.55, 25.75],
      [91.50, 25.60], [91.38, 25.55], [91.20, 25.58],
      [91.10, 25.68], [91.08, 25.78], [91.15, 25.90],
    ]],
  },
};

// ─── Helpers ──────────────────────────────────────────────────────────────────
export const SEVERITY_COLORS = {
  Critical: { bg: 'bg-red-500/10', border: 'border-red-500/40', text: 'text-red-400', dot: 'bg-red-500', hex: '#ef4444' },
  Warning:  { bg: 'bg-amber-500/10', border: 'border-amber-500/40', text: 'text-amber-400', dot: 'bg-amber-400', hex: '#f59e0b' },
  Low:      { bg: 'bg-blue-500/10', border: 'border-blue-500/40', text: 'text-blue-400', dot: 'bg-blue-400', hex: '#3b82f6' },
};

export function formatTimestamp(ts) {
  const d = new Date(ts);
  return d.toLocaleString('en-IN', {
    month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit', hour12: false,
  });
}
