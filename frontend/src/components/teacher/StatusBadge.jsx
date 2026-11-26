import { CheckCircle2, Clock, XCircle, Loader2, AlertCircle } from 'lucide-react';
import Badge from '@/components/ui/Badge';

const STATUS = {
  pending: { tone: 'warn', icon: Clock, label: 'Waiting for your review' },
  approved: { tone: 'ok', icon: CheckCircle2, label: 'Approved' },
  rejected: { tone: 'bad', icon: XCircle, label: 'Rejected' },
};
const PUBLISH = {
  not_published: { tone: 'neutral', icon: Clock, label: 'Not published' },
  queued: { tone: 'warn', icon: Clock, label: 'Queued' },
  publishing: { tone: 'brand', icon: Loader2, label: 'Publishing…' },
  published: { tone: 'ok', icon: CheckCircle2, label: 'Published' },
  failed: { tone: 'bad', icon: AlertCircle, label: 'Failed' },
};
export default function StatusBadge({ status, publishStatus }) {
  const s = STATUS[status] || { tone: 'neutral', label: status };
  const p = publishStatus ? PUBLISH[publishStatus] : null;
  return <span className="inline-flex flex-wrap items-center gap-2"><Badge tone={s.tone} icon={s.icon}>{s.label}</Badge>{p && status === 'approved' && <Badge tone={p.tone} icon={p.icon}>{p.label}</Badge>}</span>;
}
