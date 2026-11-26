import api from '@/api';

export const courseApi = {
  async subjects() { return (await api.get('/subjects/')).data; },
  /** Save the official outline for a subject, from a PDF/DOCX file or typed topics. */
  async saveOutline(subjectId, { file, topics }) {
    const body = new FormData();
    if (file) body.append('file', file);
    else body.append('topics', topics);
    return (await api.post(`/subjects/${subjectId}/outline/`, body)).data;
  },
};
