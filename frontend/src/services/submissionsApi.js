import api from '@/api';

export const submissionsApi = {
  async list() { return (await api.get('/submissions/')).data; },
  async upload(file, subjectId, onUploadProgress) {
    const body = new FormData();
    body.append('file', file);
    body.append('subject', subjectId);
    return (await api.post('/files/upload/', body, { onUploadProgress })).data;
  },
  async review(id, decision) { const response = await api.post(`/submissions/${id}/review/`, { decision }); return { ...response.data, httpStatus: response.status }; },
  async retryPublish(id) { return (await api.post(`/submissions/${id}/retry-publish/`)).data; },
};
