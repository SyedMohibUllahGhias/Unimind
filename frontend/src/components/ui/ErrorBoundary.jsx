import { Component } from 'react';
import Button from '@/components/ui/Button';

/** Last line of defence: a render error shows a way out instead of a blank page. */
export default class ErrorBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error, info) { console.error('UniMind UI error', error, info); }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div role="alert" className="grid min-h-dvh place-items-center bg-canvas p-6 text-center text-ink">
        <div className="max-w-sm">
          <h1 className="font-display text-2xl font-semibold">Something broke on this page</h1>
          <p className="mt-2 text-muted">Your chats and uploads are safe on the server. Reload to continue.</p>
          <Button className="mt-5" onClick={() => window.location.reload()}>Reload the page</Button>
        </div>
      </div>
    );
  }
}
