import { useState } from 'react';
import { AlertCircle, RefreshCw } from 'lucide-react';
import Button from '@/components/ui/Button';
import Field, { controlClass } from '@/components/ui/Field';
import RoleSwitch from '@/components/auth/RoleSwitch';
import PasswordInput from '@/components/auth/PasswordInput';
import { useAuth } from '@/context/AuthContext';
import { useSemesters } from '@/hooks/useSemesters';
import { getErrorMessage, getFieldErrors } from '@/lib/errors';
import { cx } from '@/lib/cx';

const EMPTY = { username: '', email: '', password: '', semester: '', teacher_key: '' };

export default function AuthForm() {
  const { login, register } = useAuth();
  const { semesters, loading: semestersLoading, failed: semestersFailed, reload } = useSemesters();
  const [mode, setMode] = useState('login');
  const [role, setRole] = useState('student');
  const [form, setForm] = useState(EMPTY);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});

  const isRegister = mode === 'register';
  const set = (key) => (e) => { setForm((f) => ({ ...f, [key]: e.target.value })); setFieldErrors((x) => ({ ...x, [key]: '' })); };

  const switchMode = () => { setMode(isRegister ? 'login' : 'register'); setFormError(''); setFieldErrors({}); };

  async function onSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    setSubmitting(true); setFormError(''); setFieldErrors({});
    try {
      if (isRegister) await register({ ...form, role });
      else await login({ username: form.username, password: form.password, role });
    } catch (err) {
      const fields = getFieldErrors(err);
      setFieldErrors(fields);
      if (!Object.keys(fields).length) setFormError(getErrorMessage(err, 'Could not sign you in. Check your details and try again.'));
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={onSubmit} noValidate={false} className="w-full max-w-md space-y-5 rounded-2xl border border-line bg-surface p-7 shadow-sm sm:p-8">
      <div>
        <h1 className="font-display text-2xl font-semibold tracking-tight">{isRegister ? 'Create your account' : 'Welcome back'}</h1>
        <p className="mt-1 text-sm text-muted">{isRegister ? 'Choose your role to get started.' : 'Log in to ask questions or manage course materials.'}</p>
      </div>

      <RoleSwitch value={role} onChange={setRole} />

      {formError && (
        <div role="alert" className="flex items-start gap-2 rounded-lg border border-bad/40 bg-bad/10 px-3 py-2.5 text-sm text-bad">
          <AlertCircle size={16} className="mt-0.5 shrink-0" aria-hidden="true" /> <span>{formError}</span>
        </div>
      )}

      <Field label="Username" error={fieldErrors.username}>
        {(p) => <input {...p} required autoComplete="username" autoCapitalize="none" value={form.username} onChange={set('username')} className={cx(controlClass, 'h-11')} />}
      </Field>

      {isRegister && (
        <Field label="Email" error={fieldErrors.email}>
          {(p) => <input {...p} required type="email" autoComplete="email" value={form.email} onChange={set('email')} className={cx(controlClass, 'h-11')} />}
        </Field>
      )}

      <Field label="Password" error={fieldErrors.password} hint={isRegister ? 'At least 8 characters.' : undefined}>
        {(p) => <PasswordInput {...p} value={form.password} onChange={set('password')} autoComplete={isRegister ? 'new-password' : 'current-password'} />}
      </Field>

      {isRegister && role === 'teacher' && (
        <Field label="Teacher registration key" error={fieldErrors.teacher_key}
          hint="Enter the special key provided by your administrator.">
          {(p) => <input {...p} required type="password" autoComplete="off" value={form.teacher_key} onChange={set('teacher_key')} className={cx(controlClass, 'h-11')} />}
        </Field>
      )}

      {isRegister && role === 'student' && (
        <Field label="Semester" error={fieldErrors.semester}
          hint={semestersFailed ? undefined : 'You can change this later from the top bar.'}>
          {(p) => (
            <>
              <select {...p} required value={form.semester} onChange={set('semester')} disabled={semestersLoading || semestersFailed} className={cx(controlClass, 'h-11')}>
                <option value="">{semestersLoading ? 'Loading semesters…' : 'Select your semester'}</option>
                {semesters.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
              {semestersFailed && (
                <button type="button" onClick={reload} className="mt-2 inline-flex items-center gap-1.5 text-sm font-semibold text-brand">
                  <RefreshCw size={14} aria-hidden="true" /> Could not load semesters. Retry
                </button>
              )}
            </>
          )}
        </Field>
      )}

      <Button type="submit" size="lg" className="w-full" loading={submitting}>
        {isRegister ? 'Create account' : 'Log in'}
      </Button>

      <p className="text-center text-sm text-muted">
        {isRegister ? 'Already have an account?' : 'New to UniMind?'}{' '}
        <button type="button" onClick={switchMode} className="font-semibold text-brand underline underline-offset-4">
          {isRegister ? 'Log in' : 'Create an account'}
        </button>
      </p>
    </form>
  );
}
