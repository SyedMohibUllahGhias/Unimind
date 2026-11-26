import { useEffect, useRef, useState } from 'react';
import { Check, FileText, XCircle } from 'lucide-react';
import Badge from '@/components/ui/Badge';
import Button from '@/components/ui/Button';
import ConfirmDialog from '@/components/ui/ConfirmDialog';
import StatusBadge from '@/components/teacher/StatusBadge';
import ValidationReport from '@/components/teacher/ValidationReport';
import { useAuth } from '@/context/AuthContext';
import { useDrive } from '@/context/DriveContext';
import { useSubmissions } from '@/context/SubmissionsContext';
import { relativeTime } from '@/lib/format';
import { cx } from '@/lib/cx';

export default function SubmissionCard({ submission: s }) {
  const { user } = useAuth();
  const drive = useDrive();
  const { review, retryPublish, reviewingId, lastUploadedId } = useSubmissions();
  const [confirm, setConfirm] = useState(null); // 'approve' | 'reject' | null
  const ref = useRef(null);
  const isNew = lastUploadedId === s.id;
  const busy = reviewingId === s.id;
  const pending = s.status === 'pending';
  const driveMissing = drive.loaded && !drive.connected;

  useEffect(() => { if (isNew) ref.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, [isNew]);

  async function decide() {
    const decision = confirm;
    await review(s.id, decision);
    setConfirm(null);
  }

  return (
    <article ref={ref} aria-label={s.original_name} className={cx('rounded-2xl border bg-surface p-5', isNew ? 'border-brand ring-2 ring-brand/20' : 'border-line')}>
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 items-start gap-3">
          <FileText size={20} className="mt-0.5 shrink-0 text-muted" aria-hidden="true" />
          <div className="min-w-0">
            <h3 className="truncate font-display font-semibold">{s.original_name}</h3>
            <p className="text-sm text-muted">{s.subject_name} · {s.uploaded_by_name} · {relativeTime(s.created_at)}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {isNew && <Badge tone="brand">New</Badge>}
          <StatusBadge status={s.status} publishStatus={s.publish_status} />
        </div>
      </header>

      <div className="mt-4 border-t border-line pt-4">
        <ValidationReport verification={s.verification} selectedSubject={s.subject_name} selectedSemester={user.semester_name} />
      </div>

      {s.publish_status === 'failed' && (
        <div className="mt-4 rounded-xl border border-bad/30 bg-bad/5 p-3">
          <p className="text-sm text-bad">{s.publish_error || 'Publishing failed.'}</p>
          <Button className="mt-2" size="sm" onClick={() => retryPublish(s.id)} disabled={busy}>Retry publish</Button>
        </div>
      )}

      {pending && (
        <div className="mt-5 border-t border-line pt-4">
          <p className="mb-3 text-xs text-muted">These findings are advisory. Nothing is published until you approve it.</p>
          <div className="flex flex-wrap gap-2">
            <Button icon={Check} onClick={() => setConfirm('approve')} disabled={busy || driveMissing}>Approve and publish</Button>
            <Button variant="danger" icon={XCircle} onClick={() => setConfirm('reject')} disabled={busy}>Reject</Button>
          </div>
          {driveMissing && <p className="mt-2 text-sm text-warn">Connect Google Drive from the sidebar before approving.</p>}
        </div>
      )}

      <ConfirmDialog
        open={confirm === 'approve'}
        title="Publish this material?"
        confirmLabel="Approve and publish"
        busy={busy}
        onConfirm={decide}
        onCancel={() => setConfirm(null)}
      >
        <strong className="font-semibold text-ink">{s.original_name}</strong> will be approved. UniMind will publish it to Google Drive and index it for student chat in the background.
      </ConfirmDialog>
      <ConfirmDialog
        open={confirm === 'reject'}
        title="Reject this material?"
        confirmLabel="Reject"
        tone="danger"
        busy={busy}
        onConfirm={decide}
        onCancel={() => setConfirm(null)}
      >
        <strong className="font-semibold text-ink">{s.original_name}</strong> will not be published or indexed. You can upload a corrected version later.
      </ConfirmDialog>
    </article>
  );
}
