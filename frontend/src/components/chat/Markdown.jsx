import ReactMarkdown from 'react-markdown';

// react-markdown v9 no longer accepts className, so the wrapper div carries the styling.
// Links always open in a new tab so a click never discards the conversation.
const components = {
  a: ({ node, ...props }) => <a {...props} target="_blank" rel="noopener noreferrer" />,
};

export default function Markdown({ children }) {
  return (
    <div className="md">
      <ReactMarkdown components={components}>{children || ''}</ReactMarkdown>
    </div>
  );
}
