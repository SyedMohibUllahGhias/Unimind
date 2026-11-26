import { GraduationCap, Presentation } from 'lucide-react';
import Segmented from '@/components/ui/Segmented';

const ROLES = [
  { value: 'student', label: 'Student', icon: GraduationCap },
  { value: 'teacher', label: 'Teacher', icon: Presentation },
];

export default function RoleSwitch({ value, onChange }) {
  return <Segmented label="I am a" options={ROLES} value={value} onChange={onChange} className="w-full [&>button]:flex-1" />;
}
