import { AlertCircle, Paperclip, RotateCcw } from 'lucide-react';
import Button from '@/components/ui/Button';
import { cx } from '@/lib/cx';

export default function UserMessage({ message, onRetry, retryDisabled }) {
  const failed = message.status === 'failed';
  const attachment = message.sources?.find((s) => s.attachment)?.attachment;
  return (
    <article aria-label="Your message" className={cx('flex flex-col items-end', message.fresh && 'animate-rise')}>
      <div className={cx('max-w-[88%] rounded-2xl rounded-br-md px-4 py-3 text-base leading-7 sm:max-w-[80%]',
        failed ? 'border border-bad/50 bg-bad/10' : 'bg-brandsoft', message.status === 'sending' && 'opacity-70')}>
        {attachment && (
          <div className="mb-2 flex items-center gap-2 rounded-lg bg-surface/70 px-2.5 py-1.5 text-xs font-semibold">
            <Paperclip size={13} aria-hidden="true" /> <span className="truncate">{attachment}</span>
          </div>
        )}
        <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{message.content}</p>
      </div>
      {failed && (
        <div role="alert" className="mt-2 flex max-w-[88%] flex-wrap items-center justify-end gap-x-3 gap-y-1 text-sm text-bad">
          <span className="inline-flex items-center gap-1.5"><AlertCircle size={14} aria-hidden="true" /> Not sent. {message.error}</span>
          <Button size="sm" variant="danger" icon={RotateCcw} onClick={() => onRetry(message.localId)} disabled={retryDisabled}>Try again</Button>
        </div>
      )}
    </article>
  );
}
