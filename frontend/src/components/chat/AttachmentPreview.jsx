import { FileText, Image as ImageIcon, X } from 'lucide-react';
import IconButton from '@/components/ui/IconButton';
import { formatBytes } from '@/lib/files';

export default function AttachmentPreview({ file, onRemove }) {
  const Icon = file.type?.startsWith('image/') ? ImageIcon : FileText;
  return (
    <div className="mb-2 flex max-w-sm items-center gap-3 rounded-xl border border-line bg-canvas px-3 py-2">
      <Icon size={18} className="shrink-0 text-brand" aria-hidden="true" />
      <div className="min-w-0 flex-1">
        <div className="truncate text-sm font-semibold">{file.name}</div>
        <div className="text-xs text-muted">{formatBytes(file.size)}. Used in this chat only, never saved to Drive.</div>
      </div>
      <IconButton label={`Remove ${file.name}`} onClick={onRemove} size="sm"><X size={15} aria-hidden="true" /></IconButton>
    </div>
  );
}
