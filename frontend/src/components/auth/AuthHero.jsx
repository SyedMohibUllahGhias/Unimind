import { BookOpen, FileText } from 'lucide-react';
import Logo from '@/components/ui/Logo';

/** Left panel: shows what a grounded answer looks like instead of describing it. */
export default function AuthHero() {
  return (
    <section aria-label="About UniMind" className="relative hidden flex-col justify-between overflow-hidden bg-[#0B3D38] p-12 text-[#E7F0EC] lg:flex">
      <div className="[&_svg]:rounded-lg [&_div]:text-[#E7F0EC] [&_.text-muted]:text-[#9FC2BA]"><Logo subtitle="Learning, grounded in your course" /></div>

      <div className="max-w-lg">
        <h2 className="font-display text-4xl font-semibold leading-tight tracking-tight">
          Answers that show their source.
        </h2>
        <p className="mt-4 text-lg leading-7 text-[#B9D4CD]">
          Ask about your subject and get a reply drawn from the material your teachers approved, with the file named underneath.
        </p>

        <figure aria-label="Example answer" className="mt-10 rounded-2xl bg-[#F4F8F6] p-5 text-[#14201C] shadow-2xl">
          <figcaption className="text-sm font-semibold text-[#52635D]">Database Systems, Semester 5</figcaption>
          <p className="mt-3 rounded-xl bg-[#DDF0EC] px-4 py-2.5 text-[15px]">What is the difference between 2NF and 3NF?</p>
          <div className="mt-3 flex gap-3">
            <span aria-hidden="true" className="mt-1 grid h-7 w-7 shrink-0 place-items-center rounded-full bg-[#0E6B63] text-white"><BookOpen size={14} /></span>
            <div className="min-w-0 text-[15px] leading-6">
              <p>A table is in 2NF when it has no partial dependency on a composite key. 3NF goes further and removes transitive dependencies between non-key columns.</p>
              <span className="mt-3 inline-flex items-center gap-1.5 rounded-md bg-[#FADE5E]/60 px-2 py-1 text-xs font-semibold">
                <FileText size={12} aria-hidden="true" /> Lecture 4 – Normalization.pdf
              </span>
            </div>
          </div>
        </figure>
      </div>

      <p className="text-sm text-[#9FC2BA]">Teachers review every upload before students can see it.</p>
    </section>
  );
}
