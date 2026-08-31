import { useState } from 'react';
import { X, Radio, MapPin, AlertTriangle, Send } from 'lucide-react';

export default function DispatchModal({ incident, onClose, onSuccess }) {
  const [contact, setContact]   = useState('');
  const [channel, setChannel]   = useState('phone');
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState('');

  function handleSubmit(e) {
    e.preventDefault();
    if (!contact.trim()) { setError('Please enter a phone number or officer ID.'); return; }
    setError('');
    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      onSuccess(`Alert dispatched for ${incident.id} via ${channel === 'phone' ? contact : 'Officer ' + contact}`);
      onClose();
    }, 1400);
  }

  return (
    <div className="fixed inset-0 z-[1000] flex items-center justify-center p-4"
      style={{ background: 'rgba(7,13,26,0.85)', backdropFilter: 'blur(6px)' }}
      onClick={e => e.target === e.currentTarget && onClose()}>

      <div className="relative w-full max-w-md rounded-2xl border border-surface-600 slide-up overflow-hidden"
        style={{ background: 'linear-gradient(135deg,#0d1526 0%,#111d35 100%)' }}>

        {/* Header strip */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-surface-600">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-xl bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center">
              <Radio size={15} className="text-emerald-400" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-white">Dispatch Emergency Alert</h2>
              <p className="text-xs text-gray-400 font-mono">{incident.id}</p>
            </div>
          </div>
          <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors p-1 rounded-lg hover:bg-white/5">
            <X size={18} />
          </button>
        </div>

        {/* Incident summary */}
        <div className="mx-5 mt-4 p-3 rounded-xl border border-amber-500/20 bg-amber-500/5">
          <div className="flex items-start gap-2">
            <AlertTriangle size={14} className="text-amber-400 mt-0.5 flex-shrink-0" />
            <div>
              <p className="text-xs font-semibold text-amber-300">{incident.title} — {incident.severity}</p>
              <div className="flex items-center gap-1 mt-0.5">
                <MapPin size={10} className="text-gray-500" />
                <p className="text-[11px] text-gray-400 font-mono">{incident.district} · {incident.area} ha · {incident.confidence}% confidence</p>
              </div>
            </div>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="px-5 py-4 space-y-4">
          {/* Channel toggle */}
          <div>
            <label className="block text-xs text-gray-400 mb-1.5 font-medium">Dispatch Channel</label>
            <div className="flex rounded-lg overflow-hidden border border-surface-600">
              {[['phone','📱 Phone / SMS'],['officer','🪪 Officer ID']].map(([val, lbl]) => (
                <button type="button" key={val}
                  onClick={() => { setChannel(val); setContact(''); setError(''); }}
                  className={`flex-1 py-2 text-xs font-semibold transition-colors
                    ${channel === val ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : 'text-gray-500 hover:text-gray-300'}`}>
                  {lbl}
                </button>
              ))}
            </div>
          </div>

          {/* Contact input */}
          <div>
            <label className="block text-xs text-gray-400 mb-1.5 font-medium">
              {channel === 'phone' ? 'Phone Number' : 'Officer ID'}
            </label>
            <input
              type="text"
              value={contact}
              onChange={e => { setContact(e.target.value); setError(''); }}
              placeholder={channel === 'phone' ? '+91 98765 43210' : 'OFF-NE-2024-047'}
              className="w-full px-3 py-2.5 rounded-xl border border-surface-600 text-sm text-white placeholder-gray-600
                font-mono focus:outline-none focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/20 transition-all"
              style={{ background: '#070d1a' }}
            />
            {error && <p className="text-xs text-red-400 mt-1">{error}</p>}
          </div>

          {/* Note */}
          <div>
            <label className="block text-xs text-gray-400 mb-1.5 font-medium">Alert Note (optional)</label>
            <textarea rows={2}
              placeholder="Immediate ground verification required. Coordinate with DFO office..."
              className="w-full px-3 py-2 rounded-xl border border-surface-600 text-xs text-gray-300 placeholder-gray-600
                font-mono resize-none focus:outline-none focus:border-emerald-500/50 transition-all"
              style={{ background: '#070d1a' }}
            />
          </div>

          {/* Actions */}
          <div className="flex gap-3 pt-1">
            <button type="button" onClick={onClose}
              className="flex-1 py-2.5 rounded-xl border border-surface-600 text-sm text-gray-400
                hover:text-white hover:border-gray-500 transition-all">
              Cancel
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl text-sm font-bold
                bg-emerald-500 hover:bg-emerald-400 text-white transition-all disabled:opacity-60 disabled:cursor-wait
                shadow-lg shadow-emerald-500/20">
              {loading ? (
                <>
                  <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
                  </svg>
                  Dispatching…
                </>
              ) : (
                <><Send size={14} /> Dispatch Alert</>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
