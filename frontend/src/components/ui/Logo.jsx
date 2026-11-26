import { cx } from '@/lib/cx';

export function LogoMark({ size = 36, className }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" role="img" aria-label="UniMind" className={cx('shrink-0', className)}>
      <rect width="32" height="32" rx="8" fill="rgb(var(--brand))" />
      <path d="M9 17v-7l7-3 7 3v7" fill="none" stroke="rgb(var(--on-brand))" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
      <path d="M7.5 22h17" stroke="rgb(var(--mark))" strokeWidth="3.2" strokeLinecap="round" />
    </svg>
  );
}

export default function Logo({ subtitle, className }) {
  return (
    <div className={cx('flex items-center gap-3', className)}>
      <LogoMark />
      <div className="leading-tight">
        <div className="font-display text-lg font-semibold tracking-tight">UniMind</div>
        {subtitle && <div className="text-xs text-muted">{subtitle}</div>}
      </div>
    </div>
  );
}
