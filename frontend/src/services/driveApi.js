import api from '@/api';

export const driveApi = {
  async status() { return (await api.get('/integrations/google/status/')).data; },
  async authorizationUrl() { return (await api.get('/integrations/google/connect/')).data.authorization_url; },
  async sync() { return (await api.post('/integrations/google/sync/')).data; },
};
