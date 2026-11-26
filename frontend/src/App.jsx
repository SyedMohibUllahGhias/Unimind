import { ThemeProvider } from '@/context/ThemeContext';
import { ToastProvider } from '@/context/ToastContext';
import { AuthProvider, useAuth } from '@/context/AuthContext';
import { CourseProvider } from '@/context/CourseContext';
import { DriveProvider } from '@/context/DriveContext';
import { SubmissionsProvider } from '@/context/SubmissionsContext';
import { ChatProvider } from '@/context/ChatContext';
import ErrorBoundary from '@/components/ui/ErrorBoundary';
import AuthPage from '@/components/auth/AuthPage';
import AppShell from '@/components/layout/AppShell';
import TypingDots from '@/components/ui/TypingDots';
import { LogoMark } from '@/components/ui/Logo';

function Splash() {
  return (
    <div className="grid min-h-dvh place-items-center bg-canvas">
      <div className="flex flex-col items-center gap-4"><LogoMark size={44} /><TypingDots label="Loading UniMind" /></div>
    </div>
  );
}

// Everything that depends on a logged-in person. Keyed by user id so another account starts with clean state.
function Workspace() {
  return (
    <CourseProvider>
      <DriveProvider>
        <SubmissionsProvider>
          <ChatProvider>
            <AppShell />
          </ChatProvider>
        </SubmissionsProvider>
      </DriveProvider>
    </CourseProvider>
  );
}

function Gate() {
  const { user, booting } = useAuth();
  if (booting) return <Splash />;
  if (!user) return <AuthPage />;
  return <Workspace key={user.id} />;
}

export default function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <ToastProvider>
          <AuthProvider>
            <Gate />
          </AuthProvider>
        </ToastProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}
