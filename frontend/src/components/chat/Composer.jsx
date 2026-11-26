import { useRef, useState } from 'react';
import { Paperclip, Send } from 'lucide-react';
import AttachmentPreview from '@/components/chat/AttachmentPreview';
import IconButton from '@/components/ui/IconButton';
import Spinner from '@/components/ui/Spinner';
import { useChat } from '@/context/ChatContext';
import { useCourse } from '@/context/CourseContext';
import { useToast } from '@/context/ToastContext';
import { useAutoResize } from '@/hooks/useAutoResize';
import { ACCEPT_DOCS, DOC_EXTS, LIMITS, validateFile } from '@/lib/files';
import { cx } from '@/lib/cx';

export default function Composer() {
  const { send, sending } = useChat();
  const { subject } = useCourse();
  const toast = useToast();
  const [text, setText] = useState('');
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const textRef = useRef(null);
  const inputRef = useRef(null);
  useAutoResize(textRef, text);

  const canSend = Boolean(text.trim() || file) && !sending;

  function pick(candidate) {
    if (!candidate) return;
    const problem = validateFile(candidate, { exts: DOC_EXTS, maxBytes: LIMITS.chat });
    if (problem) { toast.error(problem); return; }
    setFile(candidate);
  }

  function submit() {
    if (!canSend) return;
    // send() returns false if it refused (e.g. no semester). Keep the draft in that case.
    if (send({ text, file })) { setText(''); setFile(null); textRef.current?.focus(); }
  }

  return (
    <footer className="shrink-0 border-t border-line bg-surface px-3 pb-3 pt-3 md:px-6">
      <div className="mx-auto max-w-3xl">
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files?.[0]); }}
          className={cx('rounded-2xl border bg-canvas p-3 transition-colors focus-within:border-brand focus-within:ring-2 focus-within:ring-brand/25',
            dragging ? 'border-brand bg-brandsoft' : 'border-line')}
        >
          {file && <AttachmentPreview file={file} onRemove={() => setFile(null)} />}
          <label htmlFor="chat-input" className="sr-only">Your question</label>
          <textarea
            id="chat-input"
            ref={textRef}
            rows={1}
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => {
              // isComposing: don't send while an IME (e.g. Urdu, Chinese, Japanese) is confirming a word.
              if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); }
            }}
            onPaste={(e) => { const pasted = e.clipboardData?.files?.[0]; if (pasted) { e.preventDefault(); pick(pasted); } }}
            placeholder={dragging ? 'Drop a file to attach it' : subject ? `Ask about ${subject.name}` : 'Ask anything about your course'}
            className="max-h-44 w-full resize-none bg-transparent text-base leading-6 text-ink placeholder:text-muted/70 focus:outline-none"
          />
          <div className="mt-2 flex items-center justify-between gap-2">
            <button type="button" onClick={() => inputRef.current?.click()}
              className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2 text-sm font-semibold text-muted hover:bg-sunken hover:text-ink">
              <Paperclip size={16} aria-hidden="true" /> Attach
            </button>
            <input ref={inputRef} type="file" hidden accept={ACCEPT_DOCS} onChange={(e) => { pick(e.target.files?.[0]); e.target.value = ''; }} />
            <span className="hidden flex-1 text-xs text-muted sm:block">Enter to send, Shift+Enter for a new line</span>
            <IconButton label={sending ? 'Sending' : 'Send message'} onClick={submit} disabled={!canSend} size="lg" tone={canSend ? 'brand' : 'idle'}>
              {sending ? <Spinner size={17} /> : <Send size={17} aria-hidden="true" />}
            </IconButton>
          </div>
        </div>
        <p className="mt-2 text-center text-xs text-muted">AI can make mistakes. Check important facts against your official course material.</p>
      </div>
    </footer>
  );
}
