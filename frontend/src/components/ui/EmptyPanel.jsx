import { cx } from '@/lib/cx';

export default function EmptyPanel({ icon: Icon, title, children, action, className }) {
  return (
    <div className={cx('flex flex-col items-center rounded-2xl border border-dashed border-line px-6 py-10 text-center', className)}>
      {Icon && <Icon size={28} className="mb-3 text-muted" aria-hidden="true" />}
      <p className="font-display font-semibold">{title}</p>
      {children && <p className="mt-1 max-w-sm text-sm leading-6 text-muted">{children}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
