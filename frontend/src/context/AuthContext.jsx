import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { authApi } from '@/services/authApi';
import { SESSION_EXPIRED_EVENT } from '@/api';
import { useToast } from '@/context/ToastContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const toast = useToast();
  const [user, setUser] = useState(null);
  const [booting, setBooting] = useState(() => authApi.hasSession());
  const userRef = useRef(null);
  userRef.current = user;

  // Restore the session on first load.
  useEffect(() => {
    if (!authApi.hasSession()) return undefined;
    let alive = true;
    authApi.me()
      .then((u) => { if (alive) setUser(u); })
      .catch(() => authApi.clearSession())
      .finally(() => { if (alive) setBooting(false); });
    return () => { alive = false; };
  }, []);

  // The API layer fires this when a refresh token stops working.
  useEffect(() => {
    const onExpired = () => {
      if (!userRef.current) return;
      setUser(null);
      toast.info('Your session ended. Log in again to continue.');
    };
    window.addEventListener(SESSION_EXPIRED_EVENT, onExpired);
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, onExpired);
  }, [toast]);

  const login = useCallback(async (credentials) => {
    const u = await authApi.login(credentials);
    setUser(u);
    return u;
  }, []);

  const register = useCallback(async (details) => {
    await authApi.register(details);
    return login({ username: details.username, password: details.password, role: details.role });
  }, [login]);

  const logout = useCallback(() => { authApi.clearSession(); setUser(null); }, []);

  const value = useMemo(() => ({ user, booting, login, register, logout, updateUser: setUser, isTeacher: user?.role === 'teacher' }),
    [user, booting, login, register, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
