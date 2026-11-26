import { useId } from 'react';
import { cx } from '@/lib/cx';

export const controlClass =
  'w-full rounded-lg border border-line bg-surface px-3 text-ink placeholder:text-muted/70 transition-colors focus:border-brand focus:outline-none focus:ring-2 focus:ring-brand/25 disabled:opacity-60';

/** Label + control + hint/error, wired together for screen readers. Pass a render function as children. */
export default function Field({ label, hint, error, className, children }) {
  const id = useId();
  const describedBy = error ? `${id}-error` : hint ? `${id}-hint` : undefined;
  return (
    <div className={className}>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold">{label}</label>
      {children({ id, 'aria-describedby': describedBy, 'aria-invalid': error ? true : undefined })}
      {error
        ? <p id={`${id}-error`} className="mt-1.5 text-sm text-bad">{error}</p>
        : hint ? <p id={`${id}-hint`} className="mt-1.5 text-sm text-muted">{hint}</p> : null}
    </div>
  );
}
