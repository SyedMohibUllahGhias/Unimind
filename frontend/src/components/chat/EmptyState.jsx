import { ArrowUpRight, BookOpen } from 'lucide-react';
import { useAuth } from '@/context/AuthContext';
import { useCourse } from '@/context/CourseContext';
import { useChat } from '@/context/ChatContext';

function starters(subject, isTeacher) {
  if (subject && isTeacher) {
    return [`List the main topics covered in ${subject.name}`, `Which concepts in ${subject.name} do students usually struggle with?`, `Draft 5 quiz questions from the approved ${subject.name} material`, `Summarize what has been approved for ${subject.name}`];
  }
  if (subject) {
    return [`Summarize the main topics of ${subject.name}`, `Give me 5 revision questions on ${subject.name}`, `Explain the hardest concept in ${subject.name}`, 'Quiz me one question at a time'];
  }
  return ['Explain a topic from my syllabus', 'Help me understand a difficult concept', 'Create revision questions for this week', 'Make me a study plan'];
}

export default function EmptyState() {
  const { user, isTeacher } = useAuth();
  const { subject } = useCourse();
  const { send } = useChat();
  const needsSemester = !user.semester;

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center py-8 text-center">
      <span aria-hidden="true" className="mb-5 grid h-14 w-14 place-items-center rounded-2xl bg-brandsoft text-brand"><BookOpen size={26} /></span>
      <h2 className="font-display text-3xl font-semibold tracking-tight">Hi {user.username}, what are we learning?</h2>
      <p className="mt-3 max-w-md text-base leading-7 text-muted">
        {needsSemester
          ? 'Choose your semester in the top bar to start.'
          : subject
            ? `Answers come from approved ${subject.name} material, with the source named.`
            : 'Choose a subject in the top bar for answers drawn from that course.'}
      </p>
      {!needsSemester && (
        <ul className="mt-8 grid w-full max-w-xl gap-3 text-left sm:grid-cols-2">
          {starters(subject, isTeacher).map((q) => (
            <li key={q}>
              <button type="button" onClick={() => send({ text: q })}
                className="group flex h-full w-full items-start justify-between gap-3 rounded-xl border border-line bg-surface p-4 text-left text-[15px] leading-6 transition-colors hover:border-brand hover:bg-brandsoft">
                <span>{q}</span>
                <ArrowUpRight size={16} aria-hidden="true" className="mt-1 shrink-0 text-muted group-hover:text-brand" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
