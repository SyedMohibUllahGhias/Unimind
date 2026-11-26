import { AlertTriangle, BookOpenCheck, Clock, Paperclip } from 'lucide-react';
import SourceChip from '@/components/chat/SourceChip';
import CopyButton from '@/components/chat/CopyButton';
import { cx } from '@/lib/cx';

// Where an answer came from. "model" means no course file matched, so the reply is NOT grounded.
const MODES = {
  drive: { label: 'From course material', icon: BookOpenCheck, tone: 'text-brand' },
  history: { label: 'Reused from an earlier chat', icon: Clock, tone: 'text-muted' },
  attachment: { label: 'From your attached file', icon: Paperclip, tone: 'text-muted' },
  model: { label: 'No matching course material. General answer', icon: AlertTriangle, tone: 'text-warn' },
  limitation: { label: 'Not covered by approved course material', icon: AlertTriangle, tone: 'text-warn' },
};

export default function Provenance({ mode, sources = [], text }) {
  const meta = MODES[mode];
  const files = sources.filter((s) => s?.name);
  return (
    <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-2 px-1">
      {meta && (
        <span className={cx('inline-flex items-center gap-1.5 text-xs font-semibold', meta.tone)}>
          <meta.icon size={14} aria-hidden="true" /> {meta.label}
        </span>
      )}
      {files.map((s, i) => <SourceChip key={`${s.name}-${i}`} name={s.name} url={s.url} />)}
      <span className="ml-auto"><CopyButton text={text} /></span>
    </div>
  );
}
