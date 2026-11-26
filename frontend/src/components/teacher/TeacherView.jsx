import { GraduationCap } from 'lucide-react';
import UploadCard from '@/components/teacher/UploadCard';
import OutlineCard from '@/components/teacher/OutlineCard';
import SubmissionList from '@/components/teacher/SubmissionList';
import EmptyPanel from '@/components/ui/EmptyPanel';
import { useAuth } from '@/context/AuthContext';

export default function TeacherView() {
  const { user } = useAuth();
  if (!user.semester) {
    return (
      <div className="grid h-full place-items-center p-6">
        <EmptyPanel icon={GraduationCap} title="Choose a semester" className="max-w-md">
          Pick the semester you teach in the top bar. Uploads and reviews are organised by semester and subject.
        </EmptyPanel>
      </div>
    );
  }
  return (
    <div className="scrollbar h-full overflow-y-auto px-4 py-6 md:px-8">
      <div className="mx-auto grid max-w-6xl gap-6 lg:grid-cols-[minmax(0,1fr)_380px] lg:items-start">
        <UploadCard />
        <SubmissionList />
        <OutlineCard />
      </div>
    </div>
  );
}
