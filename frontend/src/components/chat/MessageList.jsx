import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowDown, Sparkles } from 'lucide-react';
import UserMessage from '@/components/chat/UserMessage';
import AssistantMessage from '@/components/chat/AssistantMessage';
import EmptyState from '@/components/chat/EmptyState';
import TypingDots from '@/components/ui/TypingDots';
import Skeleton from '@/components/ui/Skeleton';
import { useChat } from '@/context/ChatContext';
import { usePrefersReducedMotion } from '@/hooks/useMediaQuery';

export default function MessageList() {
  const { messages, sending, loadingMessages, retry } = useChat();
  const reduced = usePrefersReducedMotion();
  const scroller = useRef(null);
  const endRef = useRef(null);
  const nearBottom = useRef(true);
  const [showJump, setShowJump] = useState(false);

  const toEnd = useCallback((smooth) => {
    endRef.current?.scrollIntoView({ behavior: smooth && !reduced ? 'smooth' : 'auto', block: 'end' });
  }, [reduced]);

  const onScroll = () => {
    const el = scroller.current;
    const near = el.scrollHeight - el.scrollTop - el.clientHeight < 120;
    nearBottom.current = near;
    setShowJump(!near);
  };

  // Follow new messages, but never yank the reader away from something they scrolled up to read.
  useEffect(() => {
    const last = messages[messages.length - 1];
    if (nearBottom.current || last?.role === 'user') toEnd(true);
  }, [messages, sending, toEnd]);

  // Opening an old chat jumps straight to its end.
  useEffect(() => { if (!loadingMessages) toEnd(false); }, [loadingMessages, toEnd]);

  const empty = !messages.length && !loadingMessages && !sending;

  return (
    <div className="relative min-h-0 flex-1">
      <div ref={scroller} onScroll={onScroll} className="scrollbar h-full overflow-y-auto px-4 py-6 md:px-6">
        <div className="mx-auto max-w-3xl">
          {empty && <EmptyState />}
          {loadingMessages && (
            <div className="space-y-6" aria-busy="true" aria-label="Loading messages">
              <Skeleton className="ml-auto h-12 w-2/3" /><Skeleton className="h-28 w-full" /><Skeleton className="ml-auto h-12 w-1/2" />
            </div>
          )}
          {messages.length > 0 && (
            <div role="log" aria-live="polite" aria-relevant="additions" className="space-y-6">
              {messages.map((m) => (m.role === 'user'
                ? <UserMessage key={m.localId} message={m} onRetry={retry} retryDisabled={sending} />
                : <AssistantMessage key={m.localId} message={m} />))}
            </div>
          )}
          {sending && (
            <div className="mt-6 flex items-center gap-3">
              <span aria-hidden="true" className="grid h-8 w-8 place-items-center rounded-full bg-brand text-onbrand"><Sparkles size={15} /></span>
              <div className="rounded-2xl rounded-tl-md border border-line bg-surface px-4 py-2.5"><TypingDots /></div>
            </div>
          )}
          <div ref={endRef} />
        </div>
      </div>
      {showJump && (
        <button type="button" onClick={() => toEnd(true)}
          className="absolute bottom-4 left-1/2 inline-flex -translate-x-1/2 animate-fade items-center gap-1.5 rounded-full border border-line bg-surface px-3.5 py-2 text-sm font-semibold shadow-lg hover:bg-sunken">
          <ArrowDown size={15} aria-hidden="true" /> Latest messages
        </button>
      )}
    </div>
  );
}
