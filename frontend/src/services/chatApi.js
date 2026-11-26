import api from '@/api';

export const chatApi = {
  async sessions() { return (await api.get('/chats/')).data; },
  async deleteSession(sessionId) { return (await api.delete(`/chats/${sessionId}/messages/`)).data; },
  async deleteAllSessions() { return (await api.delete('/chats/')).data; },
  async messages(sessionId) { return (await api.get(`/chats/${sessionId}/messages/`)).data; },
  async ask({ message, sessionId, subjectId, attachment }) {
    const body = new FormData();
    body.append('message', message);
    if (sessionId) body.append('session_id', sessionId);
    if (subjectId) body.append('subject_id', subjectId);
    if (attachment) body.append('attachment', attachment);
    return (await api.post('/chat/ask/', body)).data;
  },
};
