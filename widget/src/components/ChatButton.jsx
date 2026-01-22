export default function ChatButton({ onClick, isOpen, config }) {
  return (
    <>
      <style>{`
        .chat-button {
          width: ${config.showButtonText ? 'auto' : '60px'};
          height: 60px;
          border-radius: 30px;
          background: ${config.accentColor};
          border: none;
          cursor: pointer;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 10px;
          padding: ${config.showButtonText ? '0 20px' : '0'};
          transition: all 0.3s ease;
          color: white;
          font-size: 14px;
          font-weight: 600;
        }

        .chat-button:hover {
          transform: scale(1.05);
          box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }

        .chat-button:active {
          transform: scale(0.95);
        }

        .chat-button-icon {
          width: 24px;
          height: 24px;
          fill: white;
        }
      `}</style>
      <button
        onClick={onClick}
        className="chat-button"
        aria-label={isOpen ? 'Close chat' : 'Open chat'}
      >
        {isOpen ? (
          <svg className="chat-button-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        ) : (
          <>
            <svg className="chat-button-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" fill="currentColor"/>
            </svg>
            {config.showButtonText && <span>{config.buttonText}</span>}
          </>
        )}
      </button>
    </>
  )
}
