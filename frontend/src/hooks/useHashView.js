import { useCallback, useEffect, useState } from 'react';

const read = () => {
  if (window.location.hash === '#/materials') return 'materials';
  if (window.location.hash === '#/profile') return 'profile';
  return 'chat';
};

/** Tiny hash router so a refresh keeps you on the same screen. Only teachers may see "materials". */
export function useHashView(materialsAllowed) {
  const [view, setViewState] = useState(read);
  useEffect(() => {
    const onChange = () => setViewState(read());
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);
  const setView = useCallback((next) => {
    window.location.hash = next === 'materials' ? '#/materials' : next === 'profile' ? '#/profile' : '#/chat';
  }, []);
  if (view === 'materials' && !materialsAllowed) return ['chat', setView];
  return [view, setView];
}
