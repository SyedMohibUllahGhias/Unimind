import { useState } from 'react';
import { FileUp, X } from 'lucide-react';
import IconButton from '@/components/ui/IconButton';
import { useToast } from '@/context/ToastContext';
import { formatBytes, validateFile } from '@/lib/files';
import { cx } from '@/lib/cx';

/** Click or drag a file in. Validates type and size before it reaches the server. */
export default function Dropzone({ file, onChange, accept, exts, maxBytes, disabled, prompt, hint }) {
  const toast = useToast();
  const [dragging, setDragging] = useState(false);

  function take(candidate) {
    if (!candidate) return;
    const problem = validateFile(candidate, { exts, maxBytes });
    if (problem) { toast.error(problem); return; }
    onChange(candidate);
  }

  if (file) {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-line bg-canvas px-4 py-3">
        <FileUp size={20} className="shrink-0 text-brand" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <div className="truncate text-sm font-semibold">{file.name}</div>
          <div className="text-xs text-muted">{formatBytes(file.size)}</div>
        </div>
        <IconButton label={`Remove ${file.name}`} onClick={() => onChange(null)} disabled={disabled}><X size={16} aria-hidden="true" /></IconButton>
      </div>
    );
  }

  return (
    <label
      onDragOver={(e) => { e.preventDefault(); if (!disabled) setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => { e.preventDefault(); setDragging(false); if (!disabled) take(e.dataTransfer.files?.[0]); }}
      className={cx('flex cursor-pointer flex-col items-center gap-1.5 rounded-xl border-2 border-dashed px-4 py-8 text-center transition-colors focus-within:border-brand',
        dragging ? 'border-brand bg-brandsoft' : 'border-line hover:border-brand/60', disabled && 'cursor-not-allowed opacity-60')}
    >
      <FileUp size={26} className="text-brand" aria-hidden="true" />
      <span className="text-sm font-semibold">{prompt}</span>
      <span className="text-xs text-muted">{hint}</span>
      <input type="file" className="sr-only" accept={accept} disabled={disabled} onChange={(e) => { take(e.target.files?.[0]); e.target.value = ''; }} />
    </label>
  );
}
