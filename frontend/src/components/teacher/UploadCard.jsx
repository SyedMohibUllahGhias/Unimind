import { useState } from 'react';
import { UploadCloud } from 'lucide-react';
import Button from '@/components/ui/Button';
import Dropzone from '@/components/teacher/Dropzone';
import { useAuth } from '@/context/AuthContext';
import { useCourse } from '@/context/CourseContext';
import { useSubmissions } from '@/context/SubmissionsContext';
import { ACCEPT_DOCS, DOC_EXTS, LIMITS, formatBytes } from '@/lib/files';

const STEPS = ['Checking the file against the subject and outline', 'Awaiting your approval'];

export default function UploadCard() {
  const { user } = useAuth();
  const { subject, subjectId } = useCourse();
  const { upload, uploading, uploadProgress } = useSubmissions();
  const [file, setFile] = useState(null);

  async function submit() {
    if (await upload(file, subjectId)) setFile(null);
  }

  return (
    <section aria-labelledby="upload-title" className="rounded-2xl border border-line bg-surface p-5">
      <h2 id="upload-title" className="font-display text-lg font-semibold">Add material</h2>
      <p className="mt-1 text-sm text-muted">
        For <strong className="font-semibold text-ink">{subject ? subject.name : 'a subject'}</strong>, {user.semester_name}.
        {!subject && ' Choose a subject in the top bar first.'}
      </p>

      <div className="mt-4">
        <Dropzone file={file} onChange={setFile} disabled={uploading || !subject} accept={ACCEPT_DOCS} exts={DOC_EXTS} maxBytes={LIMITS.upload}
          prompt="Drop a file here or click to browse" hint={`PDF, DOCX, TXT, CSV or image, up to ${formatBytes(LIMITS.upload)}`} />
      </div>

      {uploading && (
        <div className="mt-3" aria-live="polite">
          <div className="mb-1 flex justify-between text-xs text-muted"><span>{uploadProgress >= 100 ? 'Checking the document…' : 'Uploading file'}</span><span>{uploadProgress}%</span></div>
          <div className="h-2 overflow-hidden rounded-full bg-sunken"><div className="h-full rounded-full bg-brand transition-all" style={{ width: `${uploadProgress}%` }} /></div>
        </div>
      )}

      <Button className="mt-4 w-full" icon={UploadCloud} onClick={submit} loading={uploading} disabled={!file || !subject}>
        {uploading ? 'Uploading and checking…' : 'Check and submit'}
      </Button>

      <ol className="mt-5 space-y-2 border-t border-line pt-4 text-sm text-muted">
        {STEPS.map((s, i) => (
          <li key={s} className="flex gap-2.5">
            <span aria-hidden="true" className="grid h-5 w-5 shrink-0 place-items-center rounded-full bg-sunken text-xs font-semibold text-ink">{i + 1}</span>
            {s}
          </li>
        ))}
      </ol>
    </section>
  );
}
