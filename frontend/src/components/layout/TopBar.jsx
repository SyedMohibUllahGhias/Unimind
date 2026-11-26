import { Menu } from 'lucide-react';
import IconButton from '@/components/ui/IconButton';
import ScopePicker from '@/components/layout/ScopePicker';

export default function TopBar({ title, onMenu, requireSubject }) {
  return (
    <header className="flex shrink-0 flex-wrap items-center gap-x-3 gap-y-2 border-b border-line bg-surface px-3 py-2.5 md:px-6">
      <IconButton label="Open menu" onClick={onMenu} className="md:hidden"><Menu size={20} aria-hidden="true" /></IconButton>
      <h1 className="mr-auto font-display text-base font-semibold md:text-lg">{title}</h1>
      <ScopePicker requireSubject={requireSubject} />
    </header>
  );
}
