import { AlertTriangle, CheckCircle2, HelpCircle } from 'lucide-react';
import ConfidenceMeter from '@/components/teacher/ConfidenceMeter';
import { sameText } from '@/lib/format';
import { cx } from '@/lib/cx';

function Row({ label, selected, detected }) {
  const unknown = !detected;
  const match = !unknown && sameText(selected, detected);
  const Icon = unknown ? HelpCircle : match ? CheckCircle2 : AlertTriangle;
  const tone = unknown ? 'text-muted' : match ? 'text-ok' : 'text-warn';
  const verdict = unknown ? 'Not detected' : match ? 'Matches' : 'Differs, check this';
  return (
    <tr className="border-t border-line">
      <th scope="row" className="py-2 pr-3 text-left font-semibold">{label}</th>
      <td className="py-2 pr-3">{selected || 'None'}</td>
      <td className="py-2 pr-3">{detected || 'Unknown'}</td>
      <td className={cx('py-2', tone)}><span className="inline-flex items-center gap-1.5 font-semibold"><Icon size={14} aria-hidden="true" />{verdict}</span></td>
    </tr>
  );
}

/** The AI's advisory findings for one upload. The teacher makes the call. */
export default function ValidationReport({ verification, selectedSubject, selectedSemester }) {
  const v = verification || {};
  const hasFindings = v.summary || v.detected_subject || v.detected_semester || typeof v.confidence === 'number';
  if (!hasFindings) return <p className="text-sm text-muted">No findings were recorded for this file.</p>;

  const topics = v.matched_topics || [];
  const reasons = v.mismatch_reasons || [];

  return (
    <div className="space-y-4">
      {v.summary && <p className="text-sm leading-6">{v.summary}</p>}

      <div className="scrollbar overflow-x-auto">
        <table className="w-full min-w-[420px] text-sm">
          <thead>
            <tr className="text-left text-xs text-muted">
              <td className="pb-1 pr-3" /><th scope="col" className="pb-1 pr-3 font-semibold">You selected</th>
              <th scope="col" className="pb-1 pr-3 font-semibold">AI detected</th><th scope="col" className="pb-1 font-semibold">Result</th>
            </tr>
          </thead>
          <tbody>
            <Row label="Subject" selected={selectedSubject} detected={v.detected_subject} />
            <Row label="Semester" selected={selectedSemester} detected={v.detected_semester} />
          </tbody>
        </table>
      </div>

      {typeof v.confidence === 'number' && <ConfidenceMeter value={v.confidence} />}

      <div>
        <h4 className="text-sm font-semibold">Matched outline topics</h4>
        {topics.length
          ? <ul className="mt-1.5 flex flex-wrap gap-1.5">{topics.map((t) => <li key={t} className="rounded-md bg-brandsoft px-2 py-1 text-xs font-semibold text-brand">{t}</li>)}</ul>
          : <p className="mt-1 text-sm text-muted">No outline topics matched.</p>}
      </div>

      {reasons.length > 0 && (
        <div role="note" className="rounded-lg border border-warn/40 bg-warn/10 px-3 py-2.5">
          <h4 className="flex items-center gap-1.5 text-sm font-semibold text-warn"><AlertTriangle size={14} aria-hidden="true" /> Possible problems</h4>
          <ul className="mt-1.5 list-disc space-y-1 pl-5 text-sm">{reasons.map((r) => <li key={r}>{r}</li>)}</ul>
        </div>
      )}
    </div>
  );
}
