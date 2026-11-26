import { useLayoutEffect } from 'react';

/** Grow a textarea with its content up to maxPx. */
export function useAutoResize(ref, value, maxPx = 176) {
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, maxPx)}px`;
  }, [ref, value, maxPx]);
}
