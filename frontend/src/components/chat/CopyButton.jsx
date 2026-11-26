import { useEffect, useRef, useState } from 'react';
import { Check, Copy } from 'lucide-react';
import IconButton from '@/components/ui/IconButton';
import { useToast } from '@/context/ToastContext';

export default function CopyButton({ text }) {
  const [copied, setCopied] = useState(false);
  const timer = useRef();
  const toast = useToast();
  useEffect(() => () => clearTimeout(timer.current), []);

  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      clearTimeout(timer.current);
      timer.current = setTimeout(() => setCopied(false), 1500);
    } catch { toast.error('Copy is blocked in this browser. Select the text and copy it manually.'); }
  }

  return (
    <IconButton label={copied ? 'Copied' : 'Copy answer'} onClick={copy} size="sm">
      {copied ? <Check size={15} className="text-ok" aria-hidden="true" /> : <Copy size={15} aria-hidden="true" />}
    </IconButton>
  );
}
