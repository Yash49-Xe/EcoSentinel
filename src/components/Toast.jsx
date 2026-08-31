import { useEffect } from 'react';
import { CheckCircle2, X } from 'lucide-react';

export default function Toast({ message, visible, onClose }) {
  useEffect(() => {
    if (!visible) return;
    const t = setTimeout(onClose, 4200);
    return () => clearTimeout(t);
  }, [visible, onClose]);

  if (!visible) return null;

  return (
    <div className="fixed bottom-6 right-6 z-[2000] toast-in">
      <div className="flex items-start gap-3 px-4 py-3.5 rounded-2xl shadow-2xl max-w-sm border"
        style={{
          background: 'linear-gradient(135deg,#0a2e1e,#0d3a26)',
          borderColor: 'rgba(16,185,129,0.4)',
          boxShadow: '0 8px 32px rgba(16,185,129,0.15)',
        }}>
        <div className="w-8 h-8 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center flex-shrink-0 mt-0.5">
          <CheckCircle2 size={16} className="text-emerald-400" />
        </div>
        <div className="flex-1">
          <p className="text-xs font-bold text-emerald-300 mb-0.5">Alert Dispatched Successfully</p>
          <p className="text-xs text-gray-400 font-mono leading-snug">{message}</p>
        </div>
        <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors flex-shrink-0 mt-0.5">
          <X size={14} />
        </button>
      </div>
    </div>
  );
}
