import { useRef } from 'react';
import { cx } from '@/lib/cx';

/** Radio-style segmented control with arrow-key navigation. */
export default function Segmented({ label, options, value, onChange, size = 'md', className }) {
  const refs = useRef([]);
  const move = (e, index) => {
    const dir = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
    if (!dir) return;
    e.preventDefault();
    const next = (index + dir + options.length) % options.length;
    onChange(options[next].value);
    refs.current[next]?.focus();
  };
  return (
    <div role="radiogroup" aria-label={label} className={cx('inline-flex rounded-lg bg-sunken p-1', className)}>
      {options.map((o, i) => {
        const selected = o.value === value;
        return (
          <button
            key={o.value}
            ref={(el) => { refs.current[i] = el; }}
            type="button"
            role="radio"
            aria-checked={selected}
            aria-label={o.iconOnly ? o.label : undefined}
            title={o.iconOnly ? o.label : undefined}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(o.value)}
            onKeyDown={(e) => move(e, i)}
            className={cx(
              'inline-flex items-center justify-center gap-1.5 rounded-md font-semibold transition-colors',
              size === 'sm' ? 'h-7 px-2.5 text-xs' : 'h-8 px-3 text-sm',
              selected ? 'bg-surface text-ink shadow-sm' : 'text-muted hover:text-ink',
            )}
          >
            {o.icon && <o.icon size={size === 'sm' ? 14 : 15} aria-hidden="true" />}
            {!o.iconOnly && o.label}
            {typeof o.count === 'number' && o.count > 0 && (
              <span className={cx('rounded-full px-1.5 text-xs', selected ? 'bg-brand text-onbrand' : 'bg-line text-muted')}>{o.count}</span>
            )}
          </button>
        );
      })}
    </div>
  );
}
