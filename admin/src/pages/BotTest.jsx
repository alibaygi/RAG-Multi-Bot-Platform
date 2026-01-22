import { useState, useEffect, useRef } from 'react'
import { useParams, Link } from 'react-router-dom'
import './BotTest.css'

function BotTest() {
  const { id } = useParams()
  const [bot, setBot] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const messagesEndRef = useRef(null)
  const sessionId = useRef(`test-${Date.now()}`)

  useEffect(() => {
    fetchBot()
  }, [id])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const fetchBot = async () => {
    try {
      const response = await fetch(`/api/admin/bots/${id}`, {
        credentials: 'include',
      })
      if (response.ok) {
        const data = await response.json()
        setBot(data)
        // Add welcome message
        if (data.welcome_message) {
          setMessages([
            {
              role: 'assistant',
              content: data.welcome_message,
            },
          ])
        }
      }
    } catch (error) {
      console.error('Error fetching bot:', error)
    } finally {
      setLoading(false)
    }
  }

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const handleSend = async (e) => {
    e.preventDefault()
    if (!input.trim() || sending) return

    const userMessage = input.trim()
    setInput('')

    // Add user message to chat
    const newMessages = [
      ...messages,
      { role: 'user', content: userMessage },
    ]
    setMessages(newMessages)
    setSending(true)

    try {
      const response = await fetch('/api/public/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          bot_id: id,
          api_key: bot.api_key,
          session_id: sessionId.current,
          message: userMessage,
          conversation_history: messages.map((m) => ({
            role: m.role,
            content: m.content,
          })),
        }),
      })

      if (response.ok) {
        const data = await response.json()
        setMessages([
          ...newMessages,
          { role: 'assistant', content: data.response },
        ])
      } else {
        const error = await response.json()
        setMessages([
          ...newMessages,
          {
            role: 'assistant',
            content: `Error: ${error.detail || 'Failed to get response'}`,
          },
        ])
      }
    } catch (error) {
      console.error('Error sending message:', error)
      setMessages([
        ...newMessages,
        { role: 'assistant', content: 'Error: Failed to send message' },
      ])
    } finally {
      setSending(false)
    }
  }

  const clearChat = () => {
    setMessages(
      bot.welcome_message
        ? [{ role: 'assistant', content: bot.welcome_message }]
        : []
    )
    sessionId.current = `test-${Date.now()}`
  }

  if (loading) {
    return <div className="loading">Loading bot...</div>
  }

  if (!bot) {
    return <div className="loading">Bot not found</div>
  }

  return (
    <div className="bot-test-page">
      <div className="test-container">
        <div className="test-header">
          <div>
            <Link to="/" className="back-link">
              ← Back to Dashboard
            </Link>
            <h1>Test: {bot.name}</h1>
            <p className="test-subtitle">Try out your chatbot</p>
          </div>
          <button onClick={clearChat} className="btn-clear">
            Clear Chat
          </button>
        </div>

        <div className="chat-container">
          <div className="messages">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`message ${message.role === 'user' ? 'user-message' : 'assistant-message'}`}
              >
                <div className="message-avatar" style={{ background: message.role === 'user' ? '#667eea' : bot.accent_color }}>
                  {message.role === 'user' ? '👤' : '🤖'}
                </div>
                <div className="message-content">{message.content}</div>
              </div>
            ))}
            {sending && (
              <div className="message assistant-message">
                <div className="message-avatar" style={{ background: bot.accent_color }}>
                  🤖
                </div>
                <div className="message-content typing">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <form onSubmit={handleSend} className="input-form">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              disabled={sending}
            />
            <button type="submit" disabled={sending || !input.trim()}>
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}

export default BotTest
