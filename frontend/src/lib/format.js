const rtf = typeof Intl !== 'undefined' && Intl.RelativeTimeFormat ? new Intl.RelativeTimeFormat(undefined, { numeric: 'auto' }) : null;

export function relativeTime(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return '';
  const seconds = (date.getTime() - Date.now()) / 1000;
  const abs = Math.abs(seconds);
  if (abs < 60) return 'just now';
  if (!rtf) return date.toLocaleDateString();
  if (abs < 3600) return rtf.format(Math.round(seconds / 60), 'minute');
  if (abs < 86400) return rtf.format(Math.round(seconds / 3600), 'hour');
  if (abs < 604800) return rtf.format(Math.round(seconds / 86400), 'day');
  return date.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
}

const startOfDay = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();

/** Group chat sessions into Today / Yesterday / Previous 7 days / Older. */
export function groupSessions(sessions) {
  const today = startOfDay(new Date());
  const groups = [['Today', []], ['Yesterday', []], ['Previous 7 days', []], ['Older', []]];
  sessions.forEach((s) => {
    const when = new Date(s.updated_at || s.created_at);
    const diffDays = Math.round((today - startOfDay(when)) / 86400000);
    const index = diffDays <= 0 ? 0 : diffDays === 1 ? 1 : diffDays <= 7 ? 2 : 3;
    groups[index][1].push(s);
  });
  return groups.filter(([, items]) => items.length).map(([label, items]) => ({ label, items }));
}

export const sameText = (a, b) => (a || '').trim().toLowerCase() === (b || '').trim().toLowerCase();
