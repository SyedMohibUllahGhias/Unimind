import MessageList from '@/components/chat/MessageList';
import Composer from '@/components/chat/Composer';

export default function ChatView() {
  return (
    <div className="flex h-full min-h-0 flex-col">
      <MessageList />
      <Composer />
    </div>
  );
}
