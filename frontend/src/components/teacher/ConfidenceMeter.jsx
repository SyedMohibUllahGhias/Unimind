import { cx } from '@/lib/cx';

/** Percentage bar with a text label, so the meaning never depends on colour alone. */
export default function ConfidenceMeter({ value = 0 }) {
  const pct = Math.max(0, Math.min(100, Math.round(value * 100)));
  const level = pct >= 80 ? { label: 'High', bar: 'bg-ok' } : pct >= 50 ? { label: 'Medium', bar: 'bg-warn' } : { label: 'Low', bar: 'bg-bad' };
  return (
    <div>
      <div className="flex items-baseline justify-between text-sm">
        <span className="font-semibold">AI confidence</span>
        <span className="text-muted"><span className="font-semibold text-ink">{pct}%</span> · {level.label}</span>
      </div>
      <div role="progressbar" aria-label="AI confidence" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} className="mt-1.5 h-2 overflow-hidden rounded-full bg-sunken">
        <div className={cx('h-full rounded-full transition-[width] duration-500', level.bar)} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
