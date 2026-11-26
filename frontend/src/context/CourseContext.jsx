import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { courseApi } from '@/services/courseApi';
import { authApi } from '@/services/authApi';
import { useAuth } from '@/context/AuthContext';
import { useToast } from '@/context/ToastContext';
import { useSemesters } from '@/hooks/useSemesters';
import { getErrorMessage } from '@/lib/errors';
import { storage } from '@/lib/storage';

const CourseContext = createContext(null);

/** The semester + subject the person is working in. Everything else is scoped to this. */
export function CourseProvider({ children }) {
  const { user, updateUser } = useAuth();
  const toast = useToast();
  const { semesters } = useSemesters();
  const storageKey = `unimind.subject.${user.id}`; // per account, so users on a shared browser never inherit each other's pick

  const [subjects, setSubjects] = useState([]);
  const [subjectsLoading, setSubjectsLoading] = useState(false);
  const [subjectId, setSubjectId] = useState(() => storage.get(storageKey) || '');

  useEffect(() => { storage.set(storageKey, subjectId || ''); }, [storageKey, subjectId]);

  const reloadSubjects = useCallback(async () => {
    if (!user.semester) { setSubjects([]); return; }
    setSubjectsLoading(true);
    try {
      const list = await courseApi.subjects();
      setSubjects(list);
      setSubjectId((current) => (list.some((s) => String(s.id) === String(current)) ? current : ''));
    } catch (err) {
      setSubjects([]);
      toast.error(getErrorMessage(err, 'Could not load subjects.'));
    } finally { setSubjectsLoading(false); }
  }, [user.semester, toast]);

  useEffect(() => { reloadSubjects(); }, [reloadSubjects]);

  const changeSemester = useCallback(async (id) => {
    if (!id || String(id) === String(user.semester)) return;
    try {
      updateUser(await authApi.updateSemester(id));
      setSubjectId('');
    } catch (err) { toast.error(getErrorMessage(err, 'Could not change semester.')); }
  }, [user.semester, updateUser, toast]);

  const subject = useMemo(() => subjects.find((s) => String(s.id) === String(subjectId)) || null, [subjects, subjectId]);

  const value = useMemo(() => ({
    semesters, subjects, subjectsLoading, subjectId, setSubjectId, subject, reloadSubjects, changeSemester,
  }), [semesters, subjects, subjectsLoading, subjectId, subject, reloadSubjects, changeSemester]);

  return <CourseContext.Provider value={value}>{children}</CourseContext.Provider>;
}

export const useCourse = () => useContext(CourseContext);
