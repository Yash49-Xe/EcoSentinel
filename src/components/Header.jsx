import { Satellite, Activity, ShieldCheck, ChevronDown } from 'lucide-react';

export default function Header() {
  return (
    <header className="relative z-50 flex items-center justify-between px-6 py-3 border-b border-surface-600"
      style={{ background: 'linear-gradient(135deg, #070d1a 0%, #0d1a30 100%)' }}>

      {/* Left — Brand */}
      <div className="flex items-center gap-3">
        <div className="relative flex items-center justify-center w-10 h-10 rounded-xl"
          style={{ background: 'linear-gradient(135deg, #10b981, #059669)' }}>
          <Satellite size={20} className="text-white" />
          <span className="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-surface-900 blink" />
        </div>
        <div>
          <h1 className="text-base font-bold tracking-tight text-white leading-tight">
            EcoSentinel
          </h1>
          <p className="text-xs text-emerald-400/80 font-mono tracking-wider">
            AUTOMATED B2G GEOSPATIAL INTELLIGENCE
          </p>
        </div>
      </div>

      {/* Center — System Status */}
      <div className="hidden md:flex items-center gap-4">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/5">
          <Activity size={13} className="text-emerald-400 blink" />
          <span className="text-xs font-mono text-emerald-300">🛰️ Satellite Telemetry Active</span>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full border border-blue-500/30 bg-blue-500/5">
          <span className="w-2 h-2 rounded-full bg-blue-400 blink" />
          <span className="text-xs font-mono text-blue-300">LIVE FEED</span>
        </div>
      </div>

      {/* Right — User */}
      <div className="flex items-center gap-3">
        <div className="text-right hidden sm:block">
          <p className="text-sm font-semibold text-white">District Magistrate</p>
          <p className="text-xs text-emerald-400 font-mono">Northeast Zone</p>
        </div>
        <div className="flex items-center gap-2 px-3 py-2 rounded-xl border border-surface-600 cursor-pointer
          hover:border-emerald-500/40 transition-colors"
          style={{ background: '#0d1526' }}>
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center">
            <ShieldCheck size={15} className="text-white" />
          </div>
          <ChevronDown size={14} className="text-gray-400" />
        </div>
      </div>

      {/* Decorative scanline */}
      <div className="scanline" />
    </header>
  );
}
