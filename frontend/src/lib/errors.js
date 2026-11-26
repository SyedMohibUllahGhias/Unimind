/** Turn an axios error into one readable sentence. */
export function getErrorMessage(err, fallback = 'Something went wrong. Try again.') {
  if (!err) return fallback;
  if (err.code === 'ECONNABORTED') return 'The server took too long to answer. Try again in a moment.';
  if (err.request && !err.response) return 'Cannot reach the server. Check your connection and that the backend is running.';
  const data = err.response?.data;
  if (typeof data === 'string') return data.length < 200 && !data.trim().startsWith('<') ? data : fallback;
  if (data?.detail) return String(data.detail);
  if (data && typeof data === 'object') {
    const parts = Object.values(data).flat().filter((v) => typeof v === 'string');
    if (parts.length) return parts.join(' ');
  }
  return fallback;
}

/** DRF field errors ({ username: ['taken'] }) as { username: 'taken' }. */
export function getFieldErrors(err) {
  const data = err?.response?.data;
  if (!data || typeof data !== 'object' || data.detail) return {};
  const out = {};
  Object.entries(data).forEach(([key, value]) => { out[key] = Array.isArray(value) ? value.join(' ') : String(value); });
  return out;
}
