import { Filter, Inbox, AlertTriangle } from 'lucide-react';
import { DISTRICTS, SEVERITIES } from '../data/incidents';
import IncidentCard from './IncidentCard';

export default function IncidentSidebar({
  incidents, filters, onFilterChange,
  selectedIncident, onSelect, onDispatch,
}) {
  return (
    <aside className="flex flex-col h-full border-r border-surface-600 overflow-hidden"
      style={{ background: '#0a0f1e', width: '340px', minWidth: '300px' }}>

      {/* Sidebar header */}
      <div className="flex-shrink-0 px-4 pt-4 pb-3 border-b border-surface-600">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Inbox size={16} className="text-emerald-400" />
            <h2 className="text-sm font-bold text-white tracking-tight">Incident Inbox</h2>
          </div>
          <div className="flex items-center gap-1.5 px-2 py-1 rounded-full bg-red-500/10 border border-red-500/30">
            <AlertTriangle size={11} className="text-red-400" />
            <span className="text-[11px] font-mono text-red-400">{incidents.length} Active</span>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-col gap-2">
          <div className="relative">
            <Filter size={12} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none" />
            <select
              value={filters.severity}
              onChange={e => onFilterChange({ ...filters, severity: e.target.value })}
              className="w-full pl-7 pr-3 py-1.5 text-xs rounded-lg appearance-none cursor-pointer
                font-mono text-gray-300 border border-surface-600 focus:outline-none focus:border-emerald-500/50
                transition-colors"
              style={{ background: '#0d1526' }}
            >
              {SEVERITIES.map(s => (
                <option key={s} value={s}>{s === 'All' ? 'All Severities' : `⚠ ${s}`}</option>
              ))}
            </select>
          </div>
          <select
            value={filters.district}
            onChange={e => onFilterChange({ ...filters, district: e.target.value })}
            className="w-full px-3 py-1.5 text-xs rounded-lg appearance-none cursor-pointer
              font-mono text-gray-300 border border-surface-600 focus:outline-none focus:border-emerald-500/50
              transition-colors"
            style={{ background: '#0d1526' }}
          >
            {DISTRICTS.map(d => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Incident list */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-2.5">
        {incidents.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-40 text-gray-500">
            <Inbox size={32} className="mb-2 opacity-30" />
            <p className="text-sm">No incidents match filter</p>
          </div>
        ) : (
          incidents.map(inc => (
            <div key={inc.id} className="slide-up">
              <IncidentCard
                incident={inc}
                isSelected={selectedIncident?.id === inc.id}
                onSelect={onSelect}
                onDispatch={onDispatch}
              />
            </div>
          ))
        )}
      </div>

      {/* Footer stats */}
      <div className="flex-shrink-0 border-t border-surface-600 px-4 py-3">
        <div className="grid grid-cols-3 gap-2 text-center">
          <FooterStat label="Critical" value={incidents.filter(i => i.severity === 'Critical').length} color="text-red-400" />
          <FooterStat label="Warning"  value={incidents.filter(i => i.severity === 'Warning').length}  color="text-amber-400" />
          <FooterStat label="Low"      value={incidents.filter(i => i.severity === 'Low').length}      color="text-blue-400" />
        </div>
      </div>
    </aside>
  );
}

function FooterStat({ label, value, color }) {
  return (
    <div>
      <p className={`text-base font-bold font-mono ${color}`}>{value}</p>
      <p className="text-[10px] text-gray-500 uppercase tracking-wide">{label}</p>
    </div>
  );
}
