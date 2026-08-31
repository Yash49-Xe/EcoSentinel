import { MapPin, Clock, Maximize2, Radio } from 'lucide-react';
import { SEVERITY_COLORS, formatTimestamp } from '../data/incidents';

export default function IncidentCard({ incident, isSelected, onSelect, onDispatch }) {
  const sc = SEVERITY_COLORS[incident.severity];

  return (
    <div
      onClick={() => onSelect(incident)}
      className={`
        relative group cursor-pointer rounded-xl border p-3.5 transition-all duration-200
        ${sc.bg} ${sc.border}
        ${isSelected
          ? 'ring-1 ring-emerald-400/50 shadow-lg shadow-emerald-500/10'
          : 'hover:border-opacity-70'}
        ${incident.severity === 'Critical' ? 'card-critical' : ''}
      `}
    >
      {/* Top row */}
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full flex-shrink-0 ${sc.dot} ${incident.severity === 'Critical' ? 'blink' : ''}`} />
          <span className={`text-xs font-mono font-medium ${sc.text}`}>{incident.severity.toUpperCase()}</span>
        </div>
        <span className="text-xs font-mono text-gray-500">{incident.id}</span>
      </div>

      {/* Title */}
      <h3 className="text-sm font-semibold text-white mb-0.5 leading-snug group-hover:text-emerald-300 transition-colors">
        {incident.title}
      </h3>
      <div className="flex items-center gap-1 text-xs text-gray-400 mb-3">
        <MapPin size={11} className="text-gray-500" />
        <span>{incident.district}</span>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-3 gap-2 mb-3">
        <Stat label="Area" value={`${incident.area} ha`} />
        <Stat label="Confidence" value={`${incident.confidence}%`} highlight={incident.confidence >= 90} />
        <Stat label="Type" value={incident.type.split(' ')[0]} />
      </div>

      {/* Timestamp + Dispatch row */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1 text-xs text-gray-500">
          <Clock size={11} />
          <span className="font-mono">{formatTimestamp(incident.timestamp)}</span>
        </div>
        <button
          onClick={e => { e.stopPropagation(); onDispatch(incident); }}
          className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold
            bg-emerald-500/10 text-emerald-400 border border-emerald-500/30
            hover:bg-emerald-500 hover:text-white hover:border-emerald-500 transition-all duration-150"
        >
          <Radio size={11} />
          Dispatch Alert
        </button>
      </div>

      {/* Selected indicator */}
      {isSelected && (
        <div className="absolute top-0 right-0 mt-2 mr-2">
          <div className="flex items-center gap-1 text-[10px] text-emerald-400 font-mono">
            <Maximize2 size={9} /> FOCUSED
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, highlight }) {
  return (
    <div className="bg-black/20 rounded-lg px-2 py-1.5 text-center">
      <p className="text-[10px] text-gray-500 mb-0.5 uppercase tracking-wide">{label}</p>
      <p className={`text-xs font-mono font-semibold ${highlight ? 'text-emerald-400' : 'text-gray-200'}`}>{value}</p>
    </div>
  );
}
