import { useEffect, useRef } from 'react';
import { FolderCheck, LogOut, MessageSquare, Plus, Settings, X } from 'lucide-react';
import Logo from '@/components/ui/Logo';
import Button from '@/components/ui/Button';
import IconButton from '@/components/ui/IconButton';
import Badge from '@/components/ui/Badge';
import SessionList from '@/components/layout/SessionList';
import DriveStatusCard from '@/components/drive/DriveStatusCard';
import { useAuth } from '@/context/AuthContext';
import { useChat } from '@/context/ChatContext';
import { useSubmissions } from '@/context/SubmissionsContext';
import { useMediaQuery } from '@/hooks/useMediaQuery';
import { cx } from '@/lib/cx';

function NavItem({ icon: Icon, label, active, badge, onClick }) {
  return (
    <button type="button" onClick={onClick} aria-current={active ? 'page' : undefined}
      className={cx('flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-semibold transition-colors',
        active ? 'bg-brandsoft text-brand' : 'text-muted hover:bg-sunken hover:text-ink')}>
      <Icon size={17} aria-hidden="true" />
      <span className="flex-1 text-left">{label}</span>
      {badge > 0 && <Badge tone="mark">{badge} pending</Badge>}
    </button>
  );
}

export default function Sidebar({ open, onClose, view, onNavigate }) {
  const { user, isTeacher, logout } = useAuth();
  const { newChat } = useChat();
  const { pendingCount } = useSubmissions();
  const isDesktop = useMediaQuery('(min-width: 768px)');
  const ref = useRef(null);

  // Off-screen drawer must not be reachable by keyboard.
  useEffect(() => { if (ref.current) ref.current.inert = !isDesktop && !open; }, [isDesktop, open]);

  const go = (target) => { onNavigate(target); onClose(); };
  const startChat = () => { newChat(); go('chat'); };
  const displayName = [user.first_name, user.last_name].filter(Boolean).join(' ').trim();

  return (
    <aside
      ref={ref}
      aria-label="Sidebar"
      className={cx('fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-line bg-surface transition-transform duration-200 md:static md:translate-x-0',
        open ? 'translate-x-0' : '-translate-x-full')}
    >
      <div className="flex items-center justify-between p-4">
        <Logo subtitle={isTeacher ? 'Teacher workspace' : 'Student workspace'} />
        <IconButton label="Close menu" onClick={onClose} className="md:hidden"><X size={18} aria-hidden="true" /></IconButton>
      </div>

      <div className="space-y-1 px-3 pb-3">
        <Button icon={Plus} className="mb-2 w-full" onClick={startChat}>New chat</Button>
        {isTeacher && (
          <>
            <NavItem icon={MessageSquare} label="Ask questions" active={view === 'chat'} onClick={() => go('chat')} />
            <NavItem icon={FolderCheck} label="Course materials" active={view === 'materials'} badge={pendingCount} onClick={() => go('materials')} />
          </>
        )}
      </div>

      <SessionList chatViewActive={view === 'chat'} onOpen={() => go('chat')} />

      <div className="space-y-3 border-t border-line p-3">
        <DriveStatusCard />
        <NavItem icon={Settings} label="Profile" active={view === 'profile'} onClick={() => go('profile')} />
        <div className="flex items-center gap-3 px-1">
          <div aria-hidden="true" className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-brandsoft font-display font-semibold text-brand">
            {(displayName || user.username)?.[0]?.toUpperCase()}
          </div>
          <div className="min-w-0 flex-1 leading-tight">
            <div className="truncate text-sm font-semibold">{displayName || user.username}</div>
            <div className="truncate text-xs capitalize text-muted">{user.role}{user.semester_name ? `, ${user.semester_name}` : ''}</div>
          </div>
          <IconButton label="Log out" onClick={logout}><LogOut size={17} aria-hidden="true" /></IconButton>
        </div>
      </div>
    </aside>
  );
}
