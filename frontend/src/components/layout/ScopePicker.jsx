import { GraduationCap, Library } from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { useCourse } from '@/context/CourseContext';
import { controlClass } from '@/components/ui/Field';
import { cx } from '@/lib/cx';

/** Semester + subject. Every answer and upload is scoped to this pair, so it lives in the top bar. */
export default function ScopePicker({ requireSubject = false }) {
  const { user } = useAuth();
  const { semesters, subjects, subjectsLoading, subjectId, setSubjectId, changeSemester } = useCourse();
  const select = cx(controlClass, 'h-9 py-0 pl-8 pr-2 text-sm font-medium');

  return (
    <div className="flex flex-wrap items-center gap-2">
      <div className="relative">
        <GraduationCap size={15} aria-hidden="true" className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-muted" />
        <select aria-label="Semester" value={user.semester || ''} onChange={(e) => changeSemester(e.target.value)} className={select}>
          <option value="" disabled>Choose semester</option>
          {semesters.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      </div>
      <div className="relative">
        <Library size={15} aria-hidden="true" className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-muted" />
        <select
          aria-label="Subject"
          value={subjectId}
          onChange={(e) => setSubjectId(e.target.value)}
          disabled={!user.semester || subjectsLoading || !subjects.length}
          className={cx(select, 'max-w-48')}
        >
          <option value="">
            {!user.semester ? 'Choose a semester first' : subjectsLoading ? 'Loading subjects…' : !subjects.length ? 'No subjects yet' : requireSubject ? 'Choose subject' : 'All subjects'}
          </option>
          {subjects.map((s) => <option key={s.id} value={s.id}>{s.code ? `${s.code} — ${s.name}` : s.name}</option>)}
        </select>
      </div>
    </div>
  );
}
