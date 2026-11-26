import { Cloud, RefreshCw } from 'lucide-react';
import Button from '@/components/ui/Button';
import { useAuth } from '@/context/AuthContext';
import { useDrive } from '@/context/DriveContext';
import { cx } from '@/lib/cx';

export default function DriveStatusCard() {
  const { isTeacher } = useAuth();
  const { connected, loaded, error, syncing, connect, sync } = useDrive();
  const text = !loaded ? 'Checking…' : error ? 'Status unavailable' : connected ? 'Connected' : 'Not connected';
  const dot = !loaded ? 'bg-line' : error ? 'bg-bad' : connected ? 'bg-ok' : 'bg-warn';

  return (
    <section aria-label="Course Drive" className="rounded-xl border border-line bg-canvas p-3">
      <div className="flex items-center gap-2 text-sm font-semibold"><Cloud size={15} aria-hidden="true" /> Course Drive</div>
      <p className="mt-1 flex items-center gap-2 text-xs text-muted">
        <span className={cx('h-2 w-2 rounded-full', dot)} aria-hidden="true" />
        {text}{!isTeacher && ' · managed by your teachers'}
      </p>
      {isTeacher && (
        <div className="mt-3 flex gap-2">
          <Button size="sm" variant="secondary" className="flex-1" onClick={connect}>{connected ? 'Reconnect' : 'Connect'}</Button>
          <Button size="sm" variant="secondary" icon={RefreshCw} loading={syncing} disabled={!connected} onClick={sync} title="Index everything in the Drive folders">Sync</Button>
        </div>
      )}
    </section>
  );
}
