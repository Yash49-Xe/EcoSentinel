import { Layers, Radio, Shield, Eye, EyeOff } from 'lucide-react';

const LAYER_CONFIG = [
  { key: 'sar',       label: 'SAR Radar Layer',        sub: 'Cloud-Penetrating', icon: Radio,  color: 'text-purple-400', activeColor: 'border-purple-400/50 bg-purple-400/10' },
  { key: 'optical',   label: 'Optical Sentinel-2',     sub: 'Satellite Imagery', icon: Eye,    color: 'text-sky-400',    activeColor: 'border-sky-400/50 bg-sky-400/10' },
  { key: 'protected', label: 'Protected Boundary',     sub: 'Schedule-I Zones',  icon: Shield, color: 'text-emerald-400',activeColor: 'border-emerald-400/50 bg-emerald-400/10' },
];

export default function LayerToggle({ activeLayers, onToggle }) {
  return (
    <div className="absolute top-4 left-4 z-[500] flex flex-col gap-2">
      <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg mb-1"
        style={{ background: 'rgba(7,13,26,0.85)', backdropFilter: 'blur(8px)', border: '1px solid #1e3050' }}>
        <Layers size={13} className="text-emerald-400" />
        <span className="text-[11px] font-mono font-semibold text-gray-300 uppercase tracking-wider">Layer Control</span>
      </div>

      {LAYER_CONFIG.map(({ key, label, sub, icon: Icon, color, activeColor }) => {
        const active = activeLayers[key];
        return (
          <button
            key={key}
            onClick={() => onToggle(key)}
            className={`flex items-center gap-2.5 px-3 py-2 rounded-lg border transition-all duration-150 text-left
              ${active ? activeColor : 'border-surface-600 bg-surface-800/80 hover:border-gray-600'}
            `}
            style={{ backdropFilter: 'blur(8px)', WebkitBackdropFilter: 'blur(8px)', background: active ? undefined : 'rgba(13,21,38,0.85)' }}
          >
            <div className={`flex-shrink-0 ${active ? color : 'text-gray-500'} transition-colors`}>
              {active ? <Icon size={14} /> : <EyeOff size={14} />}
            </div>
            <div>
              <p className={`text-xs font-semibold leading-tight ${active ? 'text-white' : 'text-gray-400'}`}>{label}</p>
              <p className="text-[10px] text-gray-500 font-mono">{sub}</p>
            </div>
            <div className={`ml-auto w-7 h-4 rounded-full transition-all duration-200 flex items-center px-0.5
              ${active ? 'bg-emerald-500' : 'bg-gray-700'}`}>
              <div className={`w-3 h-3 rounded-full bg-white shadow transition-transform duration-200
                ${active ? 'translate-x-3' : 'translate-x-0'}`} />
            </div>
          </button>
        );
      })}
    </div>
  );
}
