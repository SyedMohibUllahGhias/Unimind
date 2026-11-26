import { useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import { controlClass } from '@/components/ui/Field';
import { cx } from '@/lib/cx';

export default function PasswordInput({ value, onChange, autoComplete, ...aria }) {
  const [shown, setShown] = useState(false);
  return (
    <div className="relative">
      <input {...aria} required minLength={8} type={shown ? 'text' : 'password'} value={value} onChange={onChange}
        autoComplete={autoComplete} className={cx(controlClass, 'h-11 pr-11')} />
      <button type="button" onClick={() => setShown((s) => !s)} aria-label={shown ? 'Hide password' : 'Show password'} aria-pressed={shown}
        className="absolute right-1.5 top-1/2 grid h-8 w-8 -translate-y-1/2 place-items-center rounded-md text-muted hover:bg-sunken hover:text-ink">
        {shown ? <EyeOff size={17} aria-hidden="true" /> : <Eye size={17} aria-hidden="true" />}
      </button>
    </div>
  );
}
