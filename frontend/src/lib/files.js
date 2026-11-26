export const DOC_EXTS = ['.pdf', '.docx', '.txt', '.csv', '.png', '.jpg', '.jpeg', '.webp'];
export const OUTLINE_EXTS = ['.pdf', '.docx'];
export const ACCEPT_DOCS = DOC_EXTS.join(',');
export const ACCEPT_OUTLINE = OUTLINE_EXTS.join(',');
// Chat limit mirrors the backend (10 MB). Teacher limits are client-side guards only.
export const LIMITS = { chat: 10 * 1024 * 1024, upload: 25 * 1024 * 1024, outline: 10 * 1024 * 1024 };

export const extOf = (name = '') => {
  const i = name.lastIndexOf('.');
  return i < 0 ? '' : name.slice(i).toLowerCase();
};

export function formatBytes(bytes) {
  if (!Number.isFinite(bytes)) return '';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/** Returns an error message, or '' when the file is acceptable. */
export function validateFile(file, { exts, maxBytes }) {
  if (!file) return 'Choose a file first.';
  if (!exts.includes(extOf(file.name))) {
    return `${file.name} is not supported. Use ${exts.map((e) => e.slice(1).toUpperCase()).join(', ')}.`;
  }
  if (file.size > maxBytes) return `${file.name} is ${formatBytes(file.size)}. The limit is ${formatBytes(maxBytes)}.`;
  if (file.size === 0) return `${file.name} is empty.`;
  return '';
}
