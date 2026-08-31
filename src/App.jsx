import { useState, useMemo } from 'react';
import { INCIDENTS } from './data/incidents';
import Header from './components/Header';
import IncidentSidebar from './components/IncidentSidebar';
import MapView from './components/MapView';
import LayerToggle from './components/LayerToggle';
import DispatchModal from './components/DispatchModal';
import Toast from './components/Toast';

const DEFAULT_FILTERS   = { severity: 'All', district: 'All Districts' };
const DEFAULT_LAYERS    = { optical: true, sar: false, protected: true };

export default function App() {
  const [filters, setFilters]               = useState(DEFAULT_FILTERS);
  const [activeLayers, setActiveLayers]     = useState(DEFAULT_LAYERS);
  const [selectedIncident, setSelected]     = useState(null);
  const [dispatchIncident, setDispatch]     = useState(null);   // which incident to dispatch
  const [toast, setToast]                   = useState({ visible: false, message: '' });

  // ── Filtered incidents ─────────────────────────────────────────────────────
  const filtered = useMemo(() => {
    return INCIDENTS.filter(inc => {
      const sevOk = filters.severity === 'All' || inc.severity === filters.severity;
      const distOk = filters.district === 'All Districts' || inc.district === filters.district;
      return sevOk && distOk;
    });
  }, [filters]);

  // ── Handlers ───────────────────────────────────────────────────────────────
  function handleToggleLayer(key) {
    setActiveLayers(prev => ({ ...prev, [key]: !prev[key] }));
  }

  function handleDispatchSuccess(msg) {
    setToast({ visible: true, message: msg });
  }

  return (
    <div className="flex flex-col h-screen overflow-hidden" style={{ background: '#070d1a' }}>
      <Header />

      <div className="flex flex-1 overflow-hidden">
        {/* Left sidebar */}
        <IncidentSidebar
          incidents={filtered}
          filters={filters}
          onFilterChange={setFilters}
          selectedIncident={selectedIncident}
          onSelect={inc => setSelected(prev => prev?.id === inc.id ? null : inc)}
          onDispatch={setDispatch}
        />

        {/* Map area */}
        <div className="relative flex-1" style={{ minHeight: 0 }}>
          <MapView
            incidents={filtered}
            selectedIncident={selectedIncident}
            activeLayers={activeLayers}
          />

          {/* Layer control overlay */}
          <LayerToggle activeLayers={activeLayers} onToggle={handleToggleLayer} />

          {/* Map legend */}
          <MapLegend />
        </div>
      </div>

      {/* Dispatch modal */}
      {dispatchIncident && (
        <DispatchModal
          incident={dispatchIncident}
          onClose={() => setDispatch(null)}
          onSuccess={handleDispatchSuccess}
        />
      )}

      {/* Toast notification */}
      <Toast
        visible={toast.visible}
        message={toast.message}
        onClose={() => setToast({ visible: false, message: '' })}
      />
    </div>
  );
}

// ── Inline legend ─────────────────────────────────────────────────────────────
function MapLegend() {
  return (
    <div className="absolute bottom-4 right-4 z-[500] rounded-xl border border-surface-600 px-3 py-2.5"
      style={{ background: 'rgba(7,13,26,0.88)', backdropFilter: 'blur(8px)' }}>
      <p className="text-[10px] font-mono text-gray-500 uppercase tracking-wider mb-2">Legend</p>
      <div className="space-y-1.5">
        <LegendItem color="#ef4444" label="Critical / Active Fire" />
        <LegendItem color="#f59e0b" label="Warning / Canopy Loss" />
        <LegendItem color="#3b82f6" label="Low / Contamination" />
        <LegendItem color="#10b981" label="Protected Boundary" dashed />
      </div>
    </div>
  );
}

function LegendItem({ color, label, dashed }) {
  return (
    <div className="flex items-center gap-2">
      <div className="w-5 h-3 rounded-sm flex-shrink-0"
        style={{
          background: color + '40',
          border: `${dashed ? '1.5px dashed' : '1.5px solid'} ${color}`,
        }} />
      <span className="text-[11px] text-gray-400 font-mono">{label}</span>
    </div>
  );
}
