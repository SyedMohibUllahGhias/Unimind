import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { driveApi } from '@/services/driveApi';
import { useToast } from '@/context/ToastContext';
import { getErrorMessage } from '@/lib/errors';

const DriveContext = createContext(null);

export function DriveProvider({ children }) {
  const toast = useToast();
  const [status, setStatus] = useState({ connected: false, loaded: false });
  const [syncing, setSyncing] = useState(false);

  const refresh = useCallback(async () => {
    try { setStatus({ ...(await driveApi.status()), loaded: true }); }
    catch { setStatus((s) => ({ ...s, loaded: true, error: true })); }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  // Google redirects back with ?drive_connected=1. Confirm it, then tidy the URL.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('drive_connected')) {
      toast.success('Google Drive connected.');
      window.history.replaceState({}, '', window.location.pathname + window.location.hash);
    }
  }, [toast]);

  const connect = useCallback(async () => {
    try { window.location.href = await driveApi.authorizationUrl(); }
    catch (err) { toast.error(getErrorMessage(err, 'Could not start the Drive connection. Check the OAuth settings.')); }
  }, [toast]);

  const sync = useCallback(async () => {
    setSyncing(true);
    try {
      const data = await driveApi.sync();
      toast.success(`Drive synced. ${data.indexed_files} new or updated ${data.indexed_files === 1 ? 'file' : 'files'} indexed.`);
    } catch (err) { toast.error(getErrorMessage(err, 'Drive sync failed.')); }
    setSyncing(false);
    refresh();
  }, [toast, refresh]);

  const value = useMemo(() => ({ ...status, syncing, connect, sync, refresh }), [status, syncing, connect, sync, refresh]);
  return <DriveContext.Provider value={value}>{children}</DriveContext.Provider>;
}

export const useDrive = () => useContext(DriveContext);
