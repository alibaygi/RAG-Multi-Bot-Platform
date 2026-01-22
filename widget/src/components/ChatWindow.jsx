import { useState, useRef, useEffect } from 'react'
import MessageList from './MessageList'
import MessageInput from './MessageInput'

export default function ChatWindow({ messages, onSendMessage, onClose, onClear, config }) {
  const [isMobile] = useState(() => window.innerWidth < 768)

  return (
    <>
      <style>{`
        .chat-window {
          position: fixed;
          ${isMobile ? `
            inset: 0;
            width: 100%;
            height: 100%;
            border-radius: 0;
          ` : `
            width: 380px;
            height: 600px;
            max-height: calc(100vh - 100px);
            border-radius: 16px;
            ${config.position === 'bottom-left' ? 'left: 20px;' : ''}
            ${config.position === 'bottom-right' ? 'right: 20px;' : ''}
            ${config.position === 'bottom-center' ? 'left: 50%; transform: translateX(-50%);' : ''}
            bottom: 90px;
          `}
          background: white;
          box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
          display: flex;
          flex-direction: column;
          z-index: 999998;
        }

        .chat-header {
          background: ${config.accentColor};
          color: white;
          padding: 16px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          border-radius: ${isMobile ? '0' : '16px 16px 0 0'};
        }

        .chat-header-left {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .chat-header-title {
          font-size: 16px;
          font-weight: 600;
        }

        .chat-header-subtitle {
          font-size: 12px;
          opacity: 0.9;
        }

        .chat-header-buttons {
          display: flex;
          gap: 8px;
        }

        .header-button {
          background: rgba(255, 255, 255, 0.2);
          border: none;
          color: white;
          width: 32px;
          height: 32px;
          border-radius: 50%;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: background 0.2s;
        }

        .header-button:hover {
          background: rgba(255, 255, 255, 0.3);
        }

        .header-icon {
          width: 18px;
          height: 18px;
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 16px;
          background: #f9fafb;
        }

        .chat-footer {
          padding: 16px;
          background: white;
          border-top: 1px solid #e5e7eb;
          border-radius: ${isMobile ? '0' : '0 0 16px 16px'};
        }

        .powered-by {
          text-align: center;
          font-size: 11px;
          color: #9ca3af;
          padding: 8px 0;
        }
      `}</style>
      <div className="chat-window">
        <div className="chat-header">
          <div className="chat-header-left">
            <div>
              <div className="chat-header-title">{config.botName}</div>
              <div className="chat-header-subtitle">Online</div>
            </div>
          </div>
          <div className="chat-header-buttons">
            <button
              onClick={onClear}
              className="header-button"
              aria-label="Clear chat"
              title="Clear chat"
            >
              <svg className="header-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
            <button
              onClick={onClose}
              className="header-button"
              aria-label="Close chat"
            >
              <svg className="header-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
        </div>
        <div className="chat-messages">
          <MessageList messages={messages} config={config} />
        </div>
        <div className="chat-footer">
          <MessageInput onSendMessage={onSendMessage} />
          <div className="powered-by">Powered by RAG Chatbot</div>
        </div>
      </div>
    </>
  )
}
