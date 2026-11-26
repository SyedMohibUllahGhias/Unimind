export default function TypingDots({ label = 'UniMind is writing' }) {
  return (
    <span role="status" className="inline-flex items-center gap-1.5 py-1">
      <span className="sr-only">{label}</span>
      {[0, 1, 2].map((i) => (
        <span key={i} aria-hidden="true" style={{ animationDelay: `${i * 0.15}s` }} className="h-2 w-2 animate-dot rounded-full bg-brand" />
      ))}
    </span>
  );
}
