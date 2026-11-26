import { AlertCircle, CheckCircle2, Info, X } from 'lucide-react';
import { cx } from '@/lib/cx';

const TONE = {
  error: { icon: AlertCircle, cls: 'border-bad/40 text-bad', label: 'Error' },
  success: { icon: CheckCircle2, cls: 'border-ok/40 text-ok', label: 'Done' },
  info: { icon: Info, cls: 'border-line text-brand', label: 'Note' },
};

export default function ToastViewport({ toasts, onDismiss }) {
  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-4 z-[70] flex flex-col items-center gap-2 px-4 sm:items-end sm:px-6">
      {toasts.map((t) => {
        const tone = TONE[t.type] || TONE.info;
        const Icon = tone.icon;
        return (
          <div key={t.id} role={t.type === 'error' ? 'alert' : 'status'}
            className={cx('pointer-events-auto flex w-full max-w-sm animate-rise items-start gap-3 rounded-xl border bg-surface px-4 py-3 text-sm shadow-lg', tone.cls)}>
            <Icon size={18} className="mt-0.5 shrink-0" aria-hidden="true" />
            <p className="flex-1 text-ink"><span className="sr-only">{tone.label}: </span>{t.message}</p>
            <button type="button" onClick={() => onDismiss(t.id)} aria-label="Dismiss message" className="rounded p-0.5 text-muted hover:text-ink">
              <X size={16} aria-hidden="true" />
            </button>
          </div>
        );
      })}
    </div>
  );
}
