import { useEffect, useId, useRef } from 'react';
import { createPortal } from 'react-dom';
import Button from '@/components/ui/Button';

const FOCUSABLE = 'button:not([disabled]),[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';

/** Modal confirmation with focus trap, Escape to close, and focus restore. */
export default function ConfirmDialog({ open, title, children, confirmLabel, cancelLabel = 'Cancel', tone = 'primary', busy = false, onConfirm, onCancel }) {
  const panelRef = useRef(null);
  const titleId = useId();
  const cancelRef = useRef(onCancel);
  const busyRef = useRef(busy);
  cancelRef.current = onCancel;
  busyRef.current = busy;

  useEffect(() => {
    if (!open) return undefined;
    const previous = document.activeElement;
    const panel = panelRef.current;
    const focusables = () => [...panel.querySelectorAll(FOCUSABLE)];
    // Start on the safe choice (Cancel), which is first in DOM order.
    focusables()[0]?.focus();

    const onKey = (e) => {
      if (e.key === 'Escape' && !busyRef.current) cancelRef.current();
      if (e.key !== 'Tab') return;
      const items = focusables();
      if (!items.length) return;
      const first = items[0]; const last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    };
    document.addEventListener('keydown', onKey);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = overflow;
      previous?.focus?.();
    };
  }, [open]);

  if (!open) return null;
  return createPortal(
    <div className="fixed inset-0 z-[60] grid place-items-center p-4">
      <div className="absolute inset-0 animate-fade bg-ink/50" onClick={() => !busy && onCancel()} aria-hidden="true" />
      <div ref={panelRef} role="alertdialog" aria-modal="true" aria-labelledby={titleId}
        className="relative w-full max-w-md animate-pop rounded-2xl border border-line bg-surface p-6 shadow-xl">
        <h2 id={titleId} className="font-display text-lg font-semibold">{title}</h2>
        <div className="mt-2 text-sm leading-6 text-muted">{children}</div>
        <div className="mt-6 flex justify-end gap-2">
          <Button variant="secondary" onClick={onCancel} disabled={busy}>{cancelLabel}</Button>
          <Button variant={tone === 'danger' ? 'danger' : 'primary'} onClick={onConfirm} loading={busy}>{confirmLabel}</Button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
