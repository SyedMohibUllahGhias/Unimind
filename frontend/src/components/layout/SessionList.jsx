import { useMemo, useState } from 'react';
import { MessageSquare, Search, Trash2 } from 'lucide-react';
import { useChat } from '@/context/ChatContext';
import Skeleton from '@/components/ui/Skeleton';
import IconButton from '@/components/ui/IconButton';
import ConfirmDialog from '@/components/ui/ConfirmDialog';
import { controlClass } from '@/components/ui/Field';
import { groupSessions } from '@/lib/format';
import { cx } from '@/lib/cx';

export default function SessionList({ onOpen, chatViewActive }) {
  const { sessions, sessionsLoading, activeId, openChat, deleteChat } = useChat();
  const [query, setQuery] = useState('');
  const [chatToDelete, setChatToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return q ? sessions.filter((s) => (s.title || '').toLowerCase().includes(q)) : sessions;
  }, [sessions, query]);
  const groups = useMemo(() => groupSessions(filtered), [filtered]);

  const open = (id) => { openChat(id); onOpen?.(); };

  async function confirmDelete() {
    if (!chatToDelete || deleting) return;
    setDeleting(true);
    if (await deleteChat(chatToDelete.id)) setChatToDelete(null);
    setDeleting(false);
  }

  return (
    <>
    <div className="flex min-h-0 flex-1 flex-col">
      {sessions.length >= 4 && (
        <div className="px-4 pb-2">
          <div className="relative">
            <Search size={15} aria-hidden="true" className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-muted" />
            <input type="search" aria-label="Search chats" placeholder="Search chats" value={query} onChange={(e) => setQuery(e.target.value)}
              className={cx(controlClass, 'h-9 pl-8 text-sm')} />
          </div>
        </div>
      )}
      <nav aria-label="Chat history" className="scrollbar min-h-0 flex-1 overflow-y-auto px-3 pb-3">
        {sessionsLoading && <div className="space-y-2 px-1 pt-1"><Skeleton className="h-9" /><Skeleton className="h-9" /><Skeleton className="h-9" /></div>}
        {!sessionsLoading && !sessions.length && <p className="px-2 py-4 text-sm text-muted">Your chats will show up here.</p>}
        {!sessionsLoading && sessions.length > 0 && !groups.length && <p className="px-2 py-4 text-sm text-muted">No chats match “{query}”.</p>}
        {groups.map((g) => (
          <div key={g.label} className="mb-3">
            <h2 className="px-2 pb-1 text-xs font-semibold text-muted">{g.label}</h2>
            <ul className="space-y-0.5">
              {g.items.map((s) => {
                const current = chatViewActive && activeId === s.id;
                return (
                  <li key={s.id}>
                    <div className={cx('group flex items-center rounded-lg',
                      current ? 'bg-brandsoft' : 'hover:bg-sunken')}>
                      <button type="button" onClick={() => open(s.id)} aria-current={current ? 'true' : undefined}
                        className="flex min-w-0 flex-1 items-center gap-2.5 px-2.5 py-2 text-left text-sm">
                        <MessageSquare size={15} aria-hidden="true" className="shrink-0 opacity-70" />
                        <span className={cx('truncate', current && 'font-semibold text-brand')}>{s.title || 'Untitled chat'}</span>
                      </button>
                      <IconButton label={`Delete ${s.title || 'chat'}`} size="sm" className="mr-1 opacity-70 hover:!text-bad"
                        onClick={() => setChatToDelete(s)}>
                        <Trash2 size={14} aria-hidden="true" />
                      </IconButton>
                    </div>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
    </div>
    <ConfirmDialog
      open={Boolean(chatToDelete)}
      title="Delete chat?"
      confirmLabel="Delete chat"
      tone="danger"
      busy={deleting}
      onConfirm={confirmDelete}
      onCancel={() => setChatToDelete(null)}
    >
      This will permanently delete “{chatToDelete?.title || 'Untitled chat'}” and all of its messages.
    </ConfirmDialog>
    </>
  );
}
