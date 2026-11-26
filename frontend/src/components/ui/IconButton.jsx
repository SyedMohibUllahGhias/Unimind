import { forwardRef } from 'react';
import { cx } from '@/lib/cx';

const SIZES = { sm: 'h-8 w-8', md: 'h-9 w-9', lg: 'h-10 w-10 rounded-xl' };
const TONES = {
  ghost: 'text-muted hover:bg-sunken hover:text-ink',
  brand: 'bg-brand text-onbrand hover:bg-brand/90',
  idle: 'bg-sunken text-muted',
};

/** Icon-only button. `label` is required: it is the accessible name and the tooltip. */
const IconButton = forwardRef(function IconButton({ label, size = 'md', tone = 'ghost', className, children, type = 'button', ...rest }, ref) {
  return (
    <button
      ref={ref}
      type={type}
      aria-label={label}
      title={label}
      className={cx('inline-flex shrink-0 items-center justify-center rounded-lg transition-colors disabled:cursor-not-allowed', SIZES[size], TONES[tone], className)}
      {...rest}
    >
      {children}
    </button>
  );
});

export default IconButton;
