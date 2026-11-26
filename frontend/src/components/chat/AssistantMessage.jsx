import { Sparkles } from 'lucide-react';
import Markdown from '@/components/chat/Markdown';
import Provenance from '@/components/chat/Provenance';
import { cx } from '@/lib/cx';

export default function AssistantMessage({ message }) {
  return (
    <article aria-label="Answer from UniMind" className={cx('flex gap-3', message.fresh && 'animate-rise')}>
      <span aria-hidden="true" className="mt-1 grid h-8 w-8 shrink-0 place-items-center rounded-full bg-brand text-onbrand"><Sparkles size={15} /></span>
      <div className="min-w-0 flex-1">
        <div className="rounded-2xl rounded-tl-md border border-line bg-surface px-4 py-3 sm:px-5">
          <Markdown>{message.content}</Markdown>
        </div>
        <Provenance mode={message.mode} sources={message.sources} text={message.content} />
      </div>
    </article>
  );
}
