import { useCallback, useEffect, useState } from 'react';
import { authApi } from '@/services/authApi';

export function useSemesters() {
  const [semesters, setSemesters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);

  const load = useCallback(async () => {
    setLoading(true); setFailed(false);
    try { setSemesters(await authApi.semesters()); } catch { setFailed(true); }
    setLoading(false);
  }, []);

  useEffect(() => { load(); }, [load]);
  return { semesters, loading, failed, reload: load };
}
