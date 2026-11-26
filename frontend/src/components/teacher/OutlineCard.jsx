import { useState } from 'react';
import { ClipboardList } from 'lucide-react';
import Button from '@/components/ui/Button';
import Badge from '@/components/ui/Badge';
import Segmented from '@/components/ui/Segmented';
import Field, { controlClass } from '@/components/ui/Field';
import Dropzone from '@/components/teacher/Dropzone';
import { useCourse } from '@/context/CourseContext';
import { useToast } from '@/context/ToastContext';
import { courseApi } from '@/services/courseApi';
import { getErrorMessage } from '@/lib/errors';
import { ACCEPT_OUTLINE, LIMITS, OUTLINE_EXTS } from '@/lib/files';
import { cx } from '@/lib/cx';

const SOURCES = [{ value: 'topics', label: 'Type topics' }, { value: 'file', label: 'Upload file' }];

export default function OutlineCard() {
  const { subject, subjectId, reloadSubjects } = useCourse();
  const toast = useToast();
  const [source, setSource] = useState('topics');
  const [topics, setTopics] = useState('');
  const [file, setFile] = useState(null);
  const [saving, setSaving] = useState(false);

  const ready = source === 'file' ? Boolean(file) : Boolean(topics.trim());

  async function save() {
    setSaving(true);
    try {
      await courseApi.saveOutline(subjectId, source === 'file' ? { file } : { topics: topics.trim() });
      await reloadSubjects();
      setTopics(''); setFile(null);
      toast.success(`Outline saved for ${subject.name}.`);
    } catch (err) { toast.error(getErrorMessage(err, 'Could not save the outline.')); }
    setSaving(false);
  }

  return (
    <section aria-labelledby="outline-title" className="rounded-2xl border border-line bg-surface p-5">
      <div className="flex items-start justify-between gap-3">
        <h2 id="outline-title" className="font-display text-lg font-semibold">Course outline</h2>
        {subject && <Badge tone={subject.has_outline ? 'ok' : 'warn'}>{subject.has_outline ? 'Outline saved' : 'No outline yet'}</Badge>}
      </div>
      <p className="mt-1 text-sm text-muted">
        Uploads are checked against this. Without one, UniMind can only compare against the subject name, so its findings are less certain.
      </p>

      <Segmented label="Outline source" size="sm" options={SOURCES} value={source} onChange={setSource} className="mt-4" />

      <div className={cx('mt-4', !subject && 'opacity-60')}>
        {source === 'topics' ? (
          <Field label="Official topics">
            {(p) => <textarea {...p} rows={5} value={topics} onChange={(e) => setTopics(e.target.value)} disabled={!subject}
              placeholder={'One topic per line, e.g.\nER modelling\nNormalization (1NF to BCNF)\nTransactions and concurrency'} className={cx(controlClass, 'py-2.5 text-sm')} />}
          </Field>
        ) : (
          <Dropzone file={file} onChange={setFile} disabled={!subject} accept={ACCEPT_OUTLINE} exts={OUTLINE_EXTS} maxBytes={LIMITS.outline}
            prompt="Drop the outline here or click to browse" hint="PDF or DOCX" />
        )}
      </div>

      <Button className="mt-4" variant="secondary" icon={ClipboardList} onClick={save} loading={saving} disabled={!subject || !ready}>
        {subject?.has_outline ? 'Replace outline' : 'Save outline'}
      </Button>
      {!subject && <p className="mt-2 text-sm text-muted">Choose a subject in the top bar first.</p>}
    </section>
  );
}
