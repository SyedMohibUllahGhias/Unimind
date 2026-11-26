import { Monitor, Moon, Sun } from 'lucide-react';
import Segmented from '@/components/ui/Segmented';
import { useTheme } from '@/context/ThemeContext';

const OPTIONS = [
  { value: 'light', label: 'Light theme', icon: Sun, iconOnly: true },
  { value: 'system', label: 'Match system theme', icon: Monitor, iconOnly: true },
  { value: 'dark', label: 'Dark theme', icon: Moon, iconOnly: true },
];

export default function ThemeToggle({ className }) {
  const { preference, setTheme } = useTheme();
  return <Segmented label="Theme" size="sm" options={OPTIONS} value={preference} onChange={setTheme} className={className} />;
}
