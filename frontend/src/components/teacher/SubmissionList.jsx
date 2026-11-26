import { useEffect, useMemo, useState } from 'react';
import { Inbox, RefreshCw } from 'lucide-react';
import Segmented from '@/components/ui/Segmented';
import Skeleton from '@/components/ui/Skeleton';
import EmptyPanel from '@/components/ui/EmptyPanel';
import IconButton from '@/components/ui/IconButton';
import SubmissionCard from '@/components/teacher/SubmissionCard';
import { useSubmissions } from '@/context/SubmissionsContext';
import { cx } from '@/lib/cx';

const EMPTY_COPY = {
  pending: ['All caught up', 'Nothing is waiting for your review.'],
  approved: ['Nothing published yet', 'Approved files will appear here.'],
  rejected: ['No rejected files', 'Files you reject will appear here.'],
  all: ['No uploads yet', 'Add a file on the right. UniMind will check it and it will show up here for your review.'],
};

export default function SubmissionList() {
  const { items, loading, refresh, pendingCount, lastUploadedId } = useSubmissions();
  const [picked, setPicked] = useState(null);
  const filter = picked ?? (pendingCount > 0 ? 'pending' : 'all');

  // A fresh upload is always pending: make sure it is in view.
  useEffect(() => { if (lastUploadedId) setPicked('pending'); }, [lastUploadedId]);

  const counts = useMemo(() => ({
    pending: pendingCount,
    approved: items.filter((s) => s.status === 'approved').length,
    rejected: items.filter((s) => s.status === 'rejected').length,
  }), [items, pendingCount]);

  const options = [
    { value: 'pending', label: 'To review', count: counts.pending },
    { value: 'approved', label: 'Published' },
    { value: 'rejected', label: 'Rejected' },
    { value: 'all', label: 'All' },
  ];
  const shown = filter === 'all' ? items : items.filter((s) => s.status === filter);
  const [emptyTitle, emptyBody] = EMPTY_COPY[filter];

  return (
    <section aria-labelledby="queue-title" className="min-w-0 lg:col-start-1 lg:row-span-2 lg:row-start-1">
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <h2 id="queue-title" className="mr-auto font-display text-lg font-semibold">Review queue</h2>
        <Segmented label="Filter submissions" size="sm" options={options} value={filter} onChange={setPicked} />
        <IconButton label="Refresh list" onClick={refresh} disabled={loading}><RefreshCw size={16} aria-hidden="true" className={cx(loading && 'animate-spin')} /></IconButton>
      </div>

      {loading && !items.length ? (
        <div className="space-y-4" aria-busy="true" aria-label="Loading submissions"><Skeleton className="h-64" /><Skeleton className="h-40" /></div>
      ) : shown.length ? (
        <div className="space-y-4">{shown.map((s) => <SubmissionCard key={s.id} submission={s} />)}</div>
      ) : (
        <EmptyPanel icon={Inbox} title={emptyTitle}>{emptyBody}</EmptyPanel>
      )}
    </section>
  );
}
