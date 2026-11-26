import AuthHero from '@/components/auth/AuthHero';
import AuthForm from '@/components/auth/AuthForm';
import ThemeToggle from '@/components/layout/ThemeToggle';
import { LogoMark } from '@/components/ui/Logo';

export default function AuthPage() {
  return (
    <div className="grid min-h-dvh bg-canvas text-ink lg:grid-cols-[1.05fr_1fr]">
      <AuthHero />
      <main className="relative flex flex-col items-center justify-center px-5 py-16">
        <div className="absolute right-4 top-4"><ThemeToggle /></div>
        <div className="mb-6 flex items-center gap-2.5 lg:hidden">
          <LogoMark size={32} />
          <span className="font-display text-xl font-semibold">UniMind</span>
        </div>
        <AuthForm />
      </main>
    </div>
  );
}
