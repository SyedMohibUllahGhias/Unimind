import { useState } from 'react';
import { KeyRound, Monitor, Trash2, UserRound } from 'lucide-react';
import Button from '@/components/ui/Button';
import Field, { controlClass } from '@/components/ui/Field';
import PasswordInput from '@/components/auth/PasswordInput';
import ThemeToggle from '@/components/layout/ThemeToggle';
import ConfirmDialog from '@/components/ui/ConfirmDialog';
import { useAuth } from '@/context/AuthContext';
import { useChat } from '@/context/ChatContext';
import { useSemesters } from '@/hooks/useSemesters';
import { authApi } from '@/services/authApi';
import { useToast } from '@/context/ToastContext';
import { getErrorMessage, getFieldErrors } from '@/lib/errors';
import { cx } from '@/lib/cx';

export default function ProfileView() {
  const { user, updateUser } = useAuth();
  const { semesters, loading: semestersLoading } = useSemesters();
  const { sessions, deleteAllChats } = useChat();
  const toast = useToast();
  const [clearHistoryOpen, setClearHistoryOpen] = useState(false);
  const [clearingHistory, setClearingHistory] = useState(false);
  const [profile, setProfile] = useState({
    first_name: user.first_name || '',
    last_name: user.last_name || '',
    semester: user.semester || '',
  });
  const [password, setPassword] = useState({ current_password: '', new_password: '', confirm_password: '' });
  const [profileErrors, setProfileErrors] = useState({});
  const [passwordErrors, setPasswordErrors] = useState({});
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);

  const setProfileField = (field) => (event) => {
    setProfile((current) => ({ ...current, [field]: event.target.value }));
    setProfileErrors((current) => ({ ...current, [field]: '' }));
  };

  async function saveProfile(event) {
    event.preventDefault();
    if (savingProfile) return;
    setSavingProfile(true);
    setProfileErrors({});
    try {
      const updated = await authApi.updateProfile(profile);
      updateUser(updated);
      toast.success('Profile updated.');
    } catch (error) {
      setProfileErrors(getFieldErrors(error));
      if (!Object.keys(getFieldErrors(error)).length) toast.error(getErrorMessage(error, 'Could not update your profile.'));
    } finally {
      setSavingProfile(false);
    }
  }

  async function changePassword(event) {
    event.preventDefault();
    if (savingPassword) return;
    setSavingPassword(true);
    setPasswordErrors({});
    try {
      const updated = await authApi.updateProfile(password);
      updateUser(updated);
      setPassword({ current_password: '', new_password: '', confirm_password: '' });
      toast.success('Password changed.');
    } catch (error) {
      setPasswordErrors(getFieldErrors(error));
      if (!Object.keys(getFieldErrors(error)).length) toast.error(getErrorMessage(error, 'Could not change your password.'));
    } finally {
      setSavingPassword(false);
    }
  }

  const setPasswordField = (field) => (event) => {
    setPassword((current) => ({ ...current, [field]: event.target.value }));
    setPasswordErrors((current) => ({ ...current, [field]: '' }));
  };

  async function confirmClearHistory() {
    if (clearingHistory) return;
    setClearingHistory(true);
    if (await deleteAllChats()) setClearHistoryOpen(false);
    setClearingHistory(false);
  }

  return (
    <div className="scrollbar h-full overflow-y-auto px-4 py-6 md:px-8">
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h2 className="font-display text-xl font-semibold">Account settings</h2>
          <p className="mt-1 text-sm text-muted">Manage your personal details, semester, password, and appearance.</p>
        </div>

        <form onSubmit={saveProfile} className="rounded-2xl border border-line bg-surface p-5 md:p-6">
          <div className="mb-5 flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-brandsoft text-brand"><UserRound size={20} aria-hidden="true" /></div>
            <div><h3 className="font-semibold">Personal details</h3><p className="text-sm text-muted">Username: <span className="font-medium text-ink">{user.username}</span></p></div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="First name" error={profileErrors.first_name}>
              {(props) => <input {...props} autoComplete="given-name" value={profile.first_name} onChange={setProfileField('first_name')} className={cx(controlClass, 'h-11')} />}
            </Field>
            <Field label="Last name" error={profileErrors.last_name}>
              {(props) => <input {...props} autoComplete="family-name" value={profile.last_name} onChange={setProfileField('last_name')} className={cx(controlClass, 'h-11')} />}
            </Field>
            <Field label="Semester" error={profileErrors.semester} hint="Changing this updates your course scope." className="sm:col-span-2">
              {(props) => (
                <select {...props} value={profile.semester || ''} onChange={setProfileField('semester')} disabled={semestersLoading} className={cx(controlClass, 'h-11')}>
                  <option value="">No semester</option>
                  {semesters.map((semester) => <option key={semester.id} value={semester.id}>{semester.name}</option>)}
                </select>
              )}
            </Field>
          </div>
          <div className="mt-5 flex justify-end"><Button type="submit" loading={savingProfile}>Save profile</Button></div>
        </form>

        <form onSubmit={changePassword} className="rounded-2xl border border-line bg-surface p-5 md:p-6">
          <div className="mb-5 flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-brandsoft text-brand"><KeyRound size={20} aria-hidden="true" /></div>
            <div><h3 className="font-semibold">Password</h3><p className="text-sm text-muted">Use at least 8 characters.</p></div>
          </div>
          <div className="grid gap-4">
            <Field label="Current password" error={passwordErrors.current_password}>
              {(props) => <PasswordInput {...props} value={password.current_password} onChange={setPasswordField('current_password')} autoComplete="current-password" />}
            </Field>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="New password" error={passwordErrors.new_password}>
                {(props) => <PasswordInput {...props} value={password.new_password} onChange={setPasswordField('new_password')} autoComplete="new-password" />}
              </Field>
              <Field label="Confirm new password" error={passwordErrors.confirm_password}>
                {(props) => <PasswordInput {...props} value={password.confirm_password} onChange={setPasswordField('confirm_password')} autoComplete="new-password" />}
              </Field>
            </div>
          </div>
          <div className="mt-5 flex justify-end"><Button type="submit" loading={savingPassword}>Change password</Button></div>
        </form>

        <section className="rounded-2xl border border-line bg-surface p-5 md:p-6">
          <div className="mb-4 flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-brandsoft text-brand"><Monitor size={20} aria-hidden="true" /></div>
            <div><h3 className="font-semibold">Appearance</h3><p className="text-sm text-muted">Choose a light, dark, or system theme.</p></div>
          </div>
          <ThemeToggle />
        </section>

        <section className="rounded-2xl border border-bad/30 bg-surface p-5 md:p-6">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-bad/10 text-bad"><Trash2 size={20} aria-hidden="true" /></div>
            <div className="min-w-0 flex-1">
              <h3 className="font-semibold">Messaging history</h3>
              <p className="text-sm text-muted">
                {sessions.length ? `You have ${sessions.length} saved ${sessions.length === 1 ? 'chat' : 'chats'}.` : 'There is no saved chat history.'}
              </p>
            </div>
            <Button variant="danger" size="sm" disabled={!sessions.length} onClick={() => setClearHistoryOpen(true)}>Clear all</Button>
          </div>
        </section>
      </div>
      <ConfirmDialog
        open={clearHistoryOpen}
        title="Clear all chat history?"
        confirmLabel="Clear history"
        tone="danger"
        busy={clearingHistory}
        onConfirm={confirmClearHistory}
        onCancel={() => setClearHistoryOpen(false)}
      >
        This permanently deletes every chat and message in your account.
      </ConfirmDialog>
    </div>
  );
}
