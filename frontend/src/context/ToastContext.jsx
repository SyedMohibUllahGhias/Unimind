import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import ToastViewport from '@/components/ui/ToastViewport';

const ToastContext = createContext(null);
const MAX_TOASTS = 3;
const DURATION = { error: 8000, success: 4500, info: 4500 };

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const timers = useRef(new Map());
  const counter = useRef(0);

  const dismiss = useCallback((id) => {
    clearTimeout(timers.current.get(id));
    timers.current.delete(id);
    setToasts((list) => list.filter((t) => t.id !== id));
  }, []);

  const push = useCallback((message, type = 'info') => {
    const id = ++counter.current;
    setToasts((list) => [...list.slice(-(MAX_TOASTS - 1)), { id, message, type }]);
    timers.current.set(id, setTimeout(() => dismiss(id), DURATION[type] || 4500));
    return id;
  }, [dismiss]);

  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  const api = useMemo(() => ({
    push,
    dismiss,
    info: (m) => push(m, 'info'),
    success: (m) => push(m, 'success'),
    error: (m) => push(m, 'error'),
  }), [push, dismiss]);

  return (
    <ToastContext.Provider value={api}>
      {children}
      <ToastViewport toasts={toasts} onDismiss={dismiss} />
    </ToastContext.Provider>
  );
}

export const useToast = () => useContext(ToastContext);
