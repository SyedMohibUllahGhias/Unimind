import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { submissionsApi } from '@/services/submissionsApi';
import { useAuth } from '@/context/AuthContext';
import { useToast } from '@/context/ToastContext';
import { getErrorMessage } from '@/lib/errors';

const SubmissionsContext = createContext(null);

/** Teacher review queue. Does nothing for students. */
export function SubmissionsProvider({ children }) {
  const { user, isTeacher } = useAuth();
  const toast = useToast();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [reviewingId, setReviewingId] = useState(null);
  const [lastUploadedId, setLastUploadedId] = useState(null);
  const previousItemsRef = useRef([]);

  const applyItems = useCallback((next) => {
    const oldById = new Map(previousItemsRef.current.map((item) => [item.id, item.publish_status]));
    next.forEach((item) => {
      const before = oldById.get(item.id);
      if (before && before !== 'published' && item.publish_status === 'published') toast.success(`${item.original_name} is published and ready for student chat.`);
      if (before && before !== 'failed' && item.publish_status === 'failed') toast.error(`${item.original_name} publishing failed: ${item.publish_error || 'Unknown error'}`);
    });
    previousItemsRef.current = next;
    setItems(next);
  }, [toast]);

  const refresh = useCallback(async () => {
    if (!isTeacher || !user.semester) { setItems([]); return; }
    setLoading(true);
    try { applyItems(await submissionsApi.list()); }
    catch (err) { toast.error(getErrorMessage(err, 'Could not load submissions.')); }
    finally { setLoading(false); }
  }, [isTeacher, user.semester, toast, applyItems]);

  useEffect(() => { refresh(); }, [refresh]);

  // Poll only while a background publish is active; always clean up the timer.
  useEffect(() => {
    if (!isTeacher || !items.some((item) => ['queued', 'publishing'].includes(item.publish_status))) return undefined;
    const timer = window.setInterval(() => {
      submissionsApi.list().then(applyItems).catch(() => {});
    }, 2000);
    return () => window.clearInterval(timer);
  }, [isTeacher, items, applyItems]);

  // Pick up changes made elsewhere when the teacher comes back to the tab.
  useEffect(() => {
    if (!isTeacher) return undefined;
    const onFocus = () => refresh();
    window.addEventListener('focus', onFocus);
    return () => window.removeEventListener('focus', onFocus);
  }, [isTeacher, refresh]);

  const upload = useCallback(async (file, subjectId) => {
    setUploading(true); setUploadProgress(0);
    try {
      const data = await submissionsApi.upload(file, subjectId, (event) => {
        if (event.total) setUploadProgress(Math.round((event.loaded * 100) / event.total));
      });
      setLastUploadedId(data.submission?.id ?? null);
      toast.success('Checked. Review the findings below, then approve or reject.');
      await refresh();
      return true;
    } catch (err) {
      toast.error(getErrorMessage(err, 'Upload failed.'));
      return false;
    } finally { setUploading(false); }
  }, [refresh, toast]);

  const review = useCallback(async (id, decision) => {
    setReviewingId(id);
    try {
      const data = await submissionsApi.review(id, decision);
      toast.success(decision === 'approve' && data.httpStatus === 202 ? 'Approved. Publishing has been queued.' : decision === 'approve' ? 'Approved.' : 'Rejected. Nothing was published.');
      await refresh();
      return data;
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not save your decision.'));
      return null;
    } finally { setReviewingId(null); }
  }, [refresh, toast]);

  const retryPublish = useCallback(async (id) => {
    setReviewingId(id);
    try { const data = await submissionsApi.retryPublish(id); toast.success('Publishing retry queued.'); await refresh(); return data; }
    catch (err) { toast.error(getErrorMessage(err, 'Could not retry publishing.')); return null; }
    finally { setReviewingId(null); }
  }, [refresh, toast]);

  const pendingCount = useMemo(() => items.filter((s) => s.status === 'pending').length, [items]);
  const value = useMemo(() => ({ items, loading, uploading, uploadProgress, reviewingId, lastUploadedId, pendingCount, refresh, upload, review, retryPublish }),
    [items, loading, uploading, uploadProgress, reviewingId, lastUploadedId, pendingCount, refresh, upload, review, retryPublish]);
  return <SubmissionsContext.Provider value={value}>{children}</SubmissionsContext.Provider>;
}

export const useSubmissions = () => useContext(SubmissionsContext);
