import { Loader2 } from 'lucide-react';
import { cx } from '@/lib/cx';

export default function Spinner({ size = 16, className }) {
  return <Loader2 size={size} aria-hidden="true" className={cx('animate-spin', className)} />;
}
