import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { chatApi } from '@/services/chatApi';
import { useAuth } from '@/context/AuthContext';
import { useCourse } from '@/context/CourseContext';
import { useToast } from '@/context/ToastContext';
import { getErrorMessage } from '@/lib/errors';

const ChatContext = createContext(null);
let localCounter = 0;
const localId = () => `local-${Date.now()}-${++localCounter}`;

export function ChatProvider({ children }) {
  const { user } = useAuth();
  const { subjectId } = useCourse();
  const toast = useToast();

  const [sessions, setSessions] = useState([]);
  const [sessionsLoading, setSessionsLoading] = useState(true);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [sending, setSending] = useState(false);

  // Refs let async callbacks see the latest values and detect that the person moved to another chat.
  const activeRef = useRef(null);
  const subjectRef = useRef(subjectId);
  const viewSeq = useRef(0);
  subjectRef.current = subjectId;

  const refreshSessions = useCallback(async () => {
    try { setSessions(await chatApi.sessions()); }
    catch (err) { toast.error(getErrorMessage(err, 'Could not load your chats.')); }
    finally { setSessionsLoading(false); }
  }, [toast]);

  useEffect(() => { refreshSessions(); }, [refreshSessions]);

  const newChat = useCallback(() => {
    viewSeq.current += 1;
    activeRef.current = null;
    setActiveId(null); setMessages([]); setLoadingMessages(false);
  }, []);

  // A different semester is a different course: start clean.
  useEffect(() => { newChat(); }, [user.semester, newChat]);

  const openChat = useCallback(async (id) => {
    const seq = ++viewSeq.current;
    activeRef.current = id;
    setActiveId(id); setMessages([]); setLoadingMessages(true);
    try {
      const rows = await chatApi.messages(id);
      if (seq === viewSeq.current) setMessages(rows.map((m) => ({ ...m, localId: `srv-${m.id}`, status: 'sent' })));
    } catch (err) {
      if (seq === viewSeq.current) toast.error(getErrorMessage(err, 'Could not open that chat.'));
    } finally { if (seq === viewSeq.current) setLoadingMessages(false); }
  }, [toast]);

  const deleteChat = useCallback(async (id) => {
    try {
      await chatApi.deleteSession(id);
      setSessions((list) => list.filter((session) => String(session.id) !== String(id)));
      if (String(activeRef.current) === String(id)) {
        viewSeq.current += 1;
        activeRef.current = null;
        setActiveId(null);
        setMessages([]);
      }
      toast.success('Chat deleted.');
      return true;
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not delete that chat.'));
      return false;
    }
  }, [toast]);

  const deleteAllChats = useCallback(async () => {
    try {
      await chatApi.deleteAllSessions();
      viewSeq.current += 1;
      activeRef.current = null;
      setActiveId(null);
      setMessages([]);
      setSessions([]);
      toast.success('All chat history deleted.');
      return true;
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not delete chat history.'));
      return false;
    }
  }, [toast]);

  const patchMessage = useCallback((id, patch) => {
    setMessages((list) => list.map((m) => (m.localId === id ? { ...m, ...patch } : m)));
  }, []);

  const deliver = useCallback(async (pending) => {
    const seq = viewSeq.current;
    setSending(true);
    patchMessage(pending.localId, { status: 'sending', error: null });
    try {
      const data = await chatApi.ask({
        message: pending.text,
        sessionId: activeRef.current,
        subjectId: subjectRef.current,
        attachment: pending.file,
      });
      refreshSessions();
      if (seq !== viewSeq.current) return; // person switched chats while waiting; the answer is saved server-side
      activeRef.current = data.session_id;
      setActiveId(data.session_id);
      setMessages((list) => [
        ...list.map((m) => (m.localId === pending.localId ? { ...m, status: 'sent' } : m)),
        { ...data.message, localId: `srv-${data.message.id}`, mode: data.retrieval, status: 'sent', fresh: true },
      ]);
    } catch (err) {
      if (seq === viewSeq.current) patchMessage(pending.localId, { status: 'failed', error: getErrorMessage(err, 'The message could not be sent.') });
    } finally { setSending(false); }
  }, [patchMessage, refreshSessions]);

  /** Returns false when the message was not accepted (nothing to send, busy, or no semester). */
  const send = useCallback(({ text = '', file = null }) => {
    const question = text.trim();
    if ((!question && !file) || sending) return false;
    if (!user.semester) { toast.error('Choose your semester in the top bar first.'); return false; }
    const pending = {
      localId: localId(), role: 'user', status: 'sending', fresh: true,
      content: question || 'Please explain this file.',
      sources: file ? [{ attachment: file.name }] : [],
      text: question, file,
    };
    setMessages((list) => [...list, pending]);
    deliver(pending);
    return true;
  }, [sending, user.semester, toast, deliver]);

  const retry = useCallback((id) => {
    if (sending) return;
    const pending = messages.find((m) => m.localId === id);
    if (pending) deliver(pending);
  }, [sending, messages, deliver]);

  const value = useMemo(() => ({
    sessions, sessionsLoading, activeId, messages, loadingMessages, sending,
    send, retry, newChat, openChat, refreshSessions, deleteChat, deleteAllChats,
  }), [sessions, sessionsLoading, activeId, messages, loadingMessages, sending, send, retry, newChat, openChat, refreshSessions, deleteChat, deleteAllChats]);

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>;
}

export const useChat = () => useContext(ChatContext);
