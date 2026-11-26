import { useEffect, useState } from 'react';
import Sidebar from '@/components/layout/Sidebar';
import TopBar from '@/components/layout/TopBar';
import ChatView from '@/components/chat/ChatView';
import TeacherView from '@/components/teacher/TeacherView';
import { useAuth } from '@/context/AuthContext';
import { useHashView } from '@/hooks/useHashView';
import ProfileView from '@/components/profile/ProfileView';

export default function AppShell() {
  const { isTeacher } = useAuth();
  const [view, setView] = useHashView(isTeacher);
  const [drawer, setDrawer] = useState(false);

  useEffect(() => {
    if (!drawer) return undefined;
    const onKey = (e) => { if (e.key === 'Escape') setDrawer(false); };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [drawer]);

  const materials = view === 'materials';
  const profile = view === 'profile';

  return (
    <div className="flex h-dvh overflow-hidden bg-canvas text-ink">
      <a href="#main" onClick={(e) => { e.preventDefault(); document.getElementById('main')?.focus(); }}
        className="sr-only z-[80] rounded-lg bg-brand px-4 py-2 font-semibold text-onbrand focus:not-sr-only focus:fixed focus:left-3 focus:top-3">
        Skip to main content
      </a>
      <Sidebar open={drawer} onClose={() => setDrawer(false)} view={view} onNavigate={setView} />
      {drawer && <div className="fixed inset-0 z-30 animate-fade bg-ink/40 md:hidden" onClick={() => setDrawer(false)} aria-hidden="true" />}

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar title={profile ? 'Profile settings' : materials ? 'Course materials' : 'Ask your course'} onMenu={() => setDrawer(true)} requireSubject={materials} />
        <main id="main" tabIndex={-1} className="min-h-0 flex-1 focus:outline-none">
          {profile ? <ProfileView /> : materials ? <TeacherView /> : <ChatView />}
        </main>
      </div>
    </div>
  );
}
