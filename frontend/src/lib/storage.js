// localStorage can throw (private mode, blocked cookies, quota). Never let that crash the UI.
export const storage = {
  get(key) { try { return window.localStorage.getItem(key); } catch { return null; } },
  set(key, value) { try { window.localStorage.setItem(key, value); } catch { /* ignore */ } },
  remove(key) { try { window.localStorage.removeItem(key); } catch { /* ignore */ } },
};
