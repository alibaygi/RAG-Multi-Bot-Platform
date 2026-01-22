import { useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

export default function MessageList({ messages, config }) {
  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <>
      <style>{`
        .message-list {
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .message {
          display: flex;
          gap: 8px;
          max-width: 85%;
        }

        .message.user {
          align-self: flex-end;
          flex-direction: row-reverse;
        }

        .message.assistant,
        .message.error {
          align-self: flex-start;
        }

        .message-bubble {
          padding: 12px 16px;
          border-radius: 16px;
          font-size: 14px;
          line-height: 1.5;
          word-wrap: break-word;
        }

        .message.user .message-bubble {
          background: ${config.accentColor};
          color: white;
          border-bottom-right-radius: 4px;
        }

        .message.assistant .message-bubble {
          background: white;
          color: #1f2937;
          border: 1px solid #e5e7eb;
          border-bottom-left-radius: 4px;
        }

        .message.error .message-bubble {
          background: #fef2f2;
          color: #991b1b;
          border: 1px solid #fecaca;
          border-bottom-left-radius: 4px;
        }

        .message-bubble p {
          margin: 0;
        }

        .message-bubble p + p {
          margin-top: 8px;
        }

        .message-bubble ul,
        .message-bubble ol {
          margin: 8px 0;
          padding-left: 20px;
        }

        .message-bubble li {
          margin: 4px 0;
        }

        .message-bubble code {
          background: rgba(0, 0, 0, 0.1);
          padding: 2px 6px;
          border-radius: 4px;
          font-size: 0.9em;
          font-family: 'Courier New', monospace;
        }

        .message-bubble pre {
          background: rgba(0, 0, 0, 0.1);
          padding: 12px;
          border-radius: 8px;
          overflow-x: auto;
          margin: 8px 0;
        }

        .message-bubble pre code {
          background: none;
          padding: 0;
        }

        .message-bubble a {
          color: ${config.accentColor};
          text-decoration: underline;
        }

        .message.user .message-bubble a {
          color: white;
        }

        .loading-message {
          display: flex;
          gap: 4px;
          padding: 12px 16px;
        }

        .loading-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #9ca3af;
          animation: loading 1.4s infinite;
        }

        .loading-dot:nth-child(2) {
          animation-delay: 0.2s;
        }

        .loading-dot:nth-child(3) {
          animation-delay: 0.4s;
        }

        @keyframes loading {
          0%, 60%, 100% {
            opacity: 0.3;
            transform: translateY(0);
          }
          30% {
            opacity: 1;
            transform: translateY(-8px);
          }
        }

        .message-sources {
          margin-top: 8px;
          font-size: 12px;
          opacity: 0.8;
          border-top: 1px solid rgba(0, 0, 0, 0.1);
          padding-top: 8px;
        }

        .source-item {
          margin: 4px 0;
        }
      `}</style>
      <div className="message-list">
        {messages.map((message, index) => {
          if (message.type === 'loading') {
            return (
              <div key={message.id || index} className="message assistant">
                <div className="message-bubble loading-message">
                  <div className="loading-dot"></div>
                  <div className="loading-dot"></div>
                  <div className="loading-dot"></div>
                </div>
              </div>
            )
          }

          return (
            <div key={index} className={`message ${message.type}`}>
              <div className="message-bubble">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
                {message.sources && message.sources.length > 0 && (
                  <div className="message-sources">
                    <strong>Sources:</strong>
                    {message.sources.map((source, idx) => (
                      <div key={idx} className="source-item">
                        • {source.source || source.metadata?.source || 'Document'}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )
        })}
        <div ref={messagesEndRef} />
      </div>
    </>
  )
}
