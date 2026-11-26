import { FileText } from 'lucide-react';

const chip = 'inline-flex max-w-full items-center gap-1.5 rounded-md bg-mark/35 px-2 py-1 text-xs font-semibold text-ink';

/** Highlighter-style tag for a course file an answer came from. */
export default function SourceChip({ name, url }) {
  const content = (<><FileText size={12} aria-hidden="true" className="shrink-0" /><span className="truncate">{name}</span></>);
  return url
    ? <a href={url} target="_blank" rel="noopener noreferrer" className={`${chip} underline-offset-2 hover:underline`}>{content}<span className="sr-only"> (opens in a new tab)</span></a>
    : <span className={chip}>{content}</span>;
}
