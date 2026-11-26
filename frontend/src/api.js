import axios from 'axios';
import { storage } from '@/lib/storage';

export const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
export const SESSION_EXPIRED_EVENT = 'unimind:session-expired';

export const tokens = {
  get access() { return storage.get('access'); },
  get refresh() { return storage.get('refresh'); },
  set({ access, refresh }) {
    if (access) storage.set('access', access);
    if (refresh) storage.set('refresh', refresh);
  },
  clear() { storage.remove('access'); storage.remove('refresh'); },
};

const api = axios.create({ baseURL: BASE });

api.interceptors.request.use((config) => {
  const token = tokens.access;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// One refresh request at a time, shared by every call that hit a 401 together.
let refreshing = null;
function refreshAccessToken() {
  if (!refreshing) {
    refreshing = axios
      .post(`${BASE}/auth/refresh/`, { refresh: tokens.refresh })
      .then(({ data }) => { tokens.set({ access: data.access, refresh: data.refresh }); return data.access; })
      .finally(() => { refreshing = null; });
  }
  return refreshing;
}

api.interceptors.response.use((response) => response, async (error) => {
  const original = error.config;
  const isAuthCall = original?.url?.includes('/auth/');
  if (error.response?.status === 401 && original && !original._retry && !isAuthCall && tokens.refresh) {
    original._retry = true;
    try {
      const access = await refreshAccessToken();
      original.headers.Authorization = `Bearer ${access}`;
      return api(original);
    } catch {
      tokens.clear();
      window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT));
    }
  }
  return Promise.reject(error);
});

export default api;
