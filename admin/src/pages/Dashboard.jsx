import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import './Dashboard.css'

function Dashboard({ onLogout }) {
  const [bots, setBots] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    fetchBots()
  }, [])

  const fetchBots = async () => {
    try {
      const response = await fetch('/api/admin/bots', {
        credentials: 'include',
      })
      if (response.ok) {
        const data = await response.json()
        setBots(data)
      }
    } catch (error) {
      console.error('Error fetching bots:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = async () => {
    try {
      await fetch('/api/admin/logout', {
        method: 'POST',
        credentials: 'include',
      })
      onLogout()
    } catch (error) {
      console.error('Logout error:', error)
    }
  }

  const handleDelete = async (botId, botName) => {
    if (!confirm(`Delete "${botName}"? This will remove all conversations and data.`)) {
      return
    }

    try {
      const response = await fetch(`/api/admin/bots/${botId}`, {
        method: 'DELETE',
        credentials: 'include',
      })
      
      if (response.ok) {
        setBots(bots.filter((b) => b.id !== botId))
      }
    } catch (error) {
      console.error('Error deleting bot:', error)
      alert('Failed to delete bot')
    }
  }

  const copyEmbedCode = (bot) => {
    const embedCode = `<!-- Add this to your website's <head> -->
<script src="http://localhost:5173/widget.js"></script>

<!-- Add this before closing </body> -->
<script>
  window.RagChatWidget.init({
    botId: "${bot.id}",
    apiKey: "${bot.api_key}",
    apiUrl: "http://localhost:8000"
  });
</script>`

    navigator.clipboard.writeText(embedCode)
    alert('Embed code copied to clipboard!')
  }

  if (loading) {
    return <div className="loading">Loading bots...</div>
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div>
          <h1>🤖 My Chatbots</h1>
          <p className="dashboard-subtitle">Manage your AI assistants</p>
        </div>
        <div className="header-actions">
          <Link to="/bots/new" className="btn btn-primary">
            + Create Bot
          </Link>
          <button onClick={handleLogout} className="btn btn-secondary">
            Logout
          </button>
        </div>
      </div>

      <div className="bots-grid">
        {bots.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🤖</div>
            <h2>No bots yet</h2>
            <p>Create your first chatbot to get started</p>
            <Link to="/bots/new" className="btn btn-primary">
              Create Bot
            </Link>
          </div>
        ) : (
          bots.map((bot) => (
            <div key={bot.id} className="bot-card">
              <div className="bot-card-header">
                <div className="bot-avatar" style={{ background: bot.accent_color }}>
                  {bot.avatar_url ? (
                    <img src={`/avatars/${bot.avatar_url.split('/').pop()}`} alt={bot.name} />
                  ) : (
                    <span>{bot.name.charAt(0).toUpperCase()}</span>
                  )}
                </div>
                <div className="bot-info">
                  <h3>{bot.name}</h3>
                  <div className="bot-stats">
                    <span>{bot.message_count} / {bot.message_limit} messages</span>
                  </div>
                </div>
              </div>

              <div className="bot-card-body">
                <p className="bot-welcome">{bot.welcome_message || 'No welcome message'}</p>
                
                {bot.source_type && (
                  <div className="bot-source">
                    <span className="source-badge">{bot.source_type}</span>
                    <span className="source-content">
                      {bot.source_content?.substring(0, 50)}...
                    </span>
                  </div>
                )}
              </div>

              <div className="bot-card-actions">
                <button
                  onClick={() => navigate(`/bots/${bot.id}/test`)}
                  className="btn-icon"
                  title="Test Bot"
                >
                  💬
                </button>
                <button
                  onClick={() => navigate(`/bots/${bot.id}/edit`)}
                  className="btn-icon"
                  title="Edit Bot"
                >
                  ✏️
                </button>
                <button
                  onClick={() => copyEmbedCode(bot)}
                  className="btn-icon"
                  title="Copy Embed Code"
                >
                  📋
                </button>
                <button
                  onClick={() => handleDelete(bot.id, bot.name)}
                  className="btn-icon btn-delete"
                  title="Delete Bot"
                >
                  🗑️
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default Dashboard
