import { useState, useEffect } from 'react'
import ChatButton from './ChatButton'
import ChatWindow from './ChatWindow'

export default function ChatWidget({ config }) {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [sessionId] = useState(() => {
    // Get or create session ID
    let id = localStorage.getItem('rag-chat-session-id')
    if (!id) {
      id = `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
      localStorage.setItem('rag-chat-session-id', id)
    }
    return id
  })

  // Load messages from localStorage
  useEffect(() => {
    const savedMessages = localStorage.getItem(`rag-chat-messages-${sessionId}`)
    if (savedMessages) {
      try {
        setMessages(JSON.parse(savedMessages))
      } catch (e) {
        console.error('Error loading messages:', e)
      }
    } else {
      // Add welcome message
      setMessages([{
        type: 'assistant',
        content: config.welcomeMessage,
        timestamp: new Date().toISOString()
      }])
    }
  }, [sessionId, config.welcomeMessage])

  // Save messages to localStorage
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem(`rag-chat-messages-${sessionId}`, JSON.stringify(messages))
    }
  }, [messages, sessionId])

  const toggleOpen = () => {
    setIsOpen(!isOpen)
  }

  const sendMessage = async (content) => {
    if (!content.trim()) return

    // Add user message
    const userMessage = {
      type: 'user',
      content: content.trim(),
      timestamp: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMessage])

    // Add loading message
    const loadingId = Date.now()
    setMessages(prev => [...prev, {
      type: 'loading',
      id: loadingId,
      timestamp: new Date().toISOString()
    }])

    try {
      const response = await fetch(`${config.apiUrl}/api/public/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          bot_id: config.botId,
          api_key: config.apiKey,
          session_id: sessionId,
          message: content.trim(),
          conversation_history: messages.slice(-10).map(m => ({
            role: m.type === 'user' ? 'user' : 'assistant',
            content: m.content
          }))
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()

      // Remove loading message and add assistant response
      setMessages(prev => [
        ...prev.filter(m => m.id !== loadingId),
        {
          type: 'assistant',
          content: data.response,
          sources: data.sources || [],
          timestamp: data.timestamp || new Date().toISOString()
        }
      ])
    } catch (error) {
      console.error('Chat error:', error)
      // Remove loading message and add error message
      setMessages(prev => [
        ...prev.filter(m => m.id !== loadingId),
        {
          type: 'error',
          content: `Sorry, I encountered an error: ${error.message}`,
          timestamp: new Date().toISOString()
        }
      ])
    }
  }

  const clearChat = () => {
    setMessages([{
      type: 'assistant',
      content: config.welcomeMessage,
      timestamp: new Date().toISOString()
    }])
    localStorage.removeItem(`rag-chat-messages-${sessionId}`)
  }

  return (
    <>
      <style>{`
        .rag-chat-widget-container {
          position: fixed;
          z-index: 999999;
          ${config.position === 'bottom-left' ? 'left: 20px;' : ''}
          ${config.position === 'bottom-right' ? 'right: 20px;' : ''}
          ${config.position === 'bottom-center' ? 'left: 50%; transform: translateX(-50%);' : ''}
          bottom: 20px;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }
      `}</style>
      <div className="rag-chat-widget-container">
        {isOpen && (
          <ChatWindow
            messages={messages}
            onSendMessage={sendMessage}
            onClose={toggleOpen}
            onClear={clearChat}
            config={config}
          />
        )}
        <ChatButton
          onClick={toggleOpen}
          isOpen={isOpen}
          config={config}
        />
      </div>
    </>
  )
}
