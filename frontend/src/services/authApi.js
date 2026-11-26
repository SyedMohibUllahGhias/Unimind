import api, { tokens } from '@/api';

export const authApi = {
  async login({ username, password, role }) {
    const { data } = await api.post('/auth/login/', { username, password, role });
    tokens.set({ access: data.access, refresh: data.refresh });
    return data.user;
  },
  async register({ username, email, password, role, semester, teacher_key }) {
    const body = { username, email, password, role };
    if (role === 'student') body.semester = semester;
    if (role === 'teacher') body.teacher_key = teacher_key;
    await api.post('/auth/register/', body);
  },
  async me() { return (await api.get('/auth/me/')).data; },
  async updateSemester(semester) { return (await api.patch('/auth/me/', { semester })).data; },
  async updateProfile(payload) { return (await api.patch('/auth/me/', payload)).data; },
  async semesters() { return (await api.get('/semesters/')).data; },
  clearSession() { tokens.clear(); },
  hasSession() { return Boolean(tokens.access); },
};
