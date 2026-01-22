import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import './BotForm.css'

function BotForm() {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = Boolean(id)

  const [loading, setLoading] = useState(isEdit)
  const [saving, setSaving] = useState(false)
  const [ingesting, setIngesting] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const [formData, setFormData] = useState({
    name: '',
    welcome_message: '',
    accent_color: '#3B82F6',
    position: 'bottom-right',
    show_button_text: false,
    button_text: 'Chat with us',
    source_type: 'url',
    source_content: '',
    message_limit: 1000,
  })

  useEffect(() => {
    if (isEdit) {
      fetchBot()
    }
  }, [id])

  const fetchBot = async () => {
    try {
      const response = await fetch(`/api/admin/bots/${id}`, {
        credentials: 'include',
      })
      if (response.ok) {
        const data = await response.json()
        setFormData(data)
      }
    } catch (error) {
      console.error('Error fetching bot:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value,
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSaving(true)

    try {
      const url = isEdit ? `/api/admin/bots/${id}` : '/api/admin/bots'
      const method = isEdit ? 'PUT' : 'POST'

      // For file uploads on new bots, set a placeholder source_content
      const dataToSend = { ...formData }
      if (dataToSend.source_type === 'file' && !dataToSend.source_content) {
        dataToSend.source_content = 'pending_upload'
      }

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify(dataToSend),
      })

      if (response.ok) {
        const data = await response.json()
        // If it's a new bot with file upload, redirect to edit page instead of dashboard
        if (!isEdit && formData.source_type === 'file') {
          navigate(`/bots/${data.id}`)
        } else {
          navigate('/')
        }
      } else {
        const data = await response.json()
        const errorMsg = typeof data.detail === 'string' 
          ? data.detail 
          : JSON.stringify(data.detail) || 'Failed to save bot'
        alert(errorMsg)
      }
    } catch (error) {
      console.error('Error saving bot:', error)
      alert('Failed to save bot: ' + error.message)
    } finally {
      setSaving(false)
    }
  }

  const handleIngest = async () => {
    if (!isEdit) {
      alert('Please save the bot first before ingesting content')
      return
    }

    setIngesting(true)

    try {
      const response = await fetch(`/api/admin/bots/${id}/ingest`, {
        method: 'POST',
        credentials: 'include',
      })

      const data = await response.json()

      if (response.ok && data.success) {
        alert(`Success! Ingested ${data.chunks} chunks`)
      } else {
        alert(data.message || 'Failed to ingest content')
      }
    } catch (error) {
      console.error('Error ingesting content:', error)
      alert('Failed to ingest content')
    } finally {
      setIngesting(false)
    }
  }

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0])
  }

  const handleFileUpload = async () => {
    if (!isEdit) {
      alert('Please save the bot first before uploading files')
      return
    }

    if (!selectedFile) {
      alert('Please select a file to upload')
      return
    }

    setUploading(true)

    try {
      const formDataUpload = new FormData()
      formDataUpload.append('file', selectedFile)

      const response = await fetch(`/api/admin/bots/${id}/upload`, {
        method: 'POST',
        credentials: 'include',
        body: formDataUpload,
      })

      const data = await response.json()

      if (response.ok && data.success) {
        alert(`Success! Uploaded and ingested ${data.chunks} chunks`)
        setSelectedFile(null)
        // Refresh bot data
        await fetchBot()
      } else {
        alert(data.message || 'Failed to upload file')
      }
    } catch (error) {
      console.error('Error uploading file:', error)
      alert('Failed to upload file')
    } finally {
      setUploading(false)
    }
  }

  if (loading) {
    return <div className="loading">Loading bot...</div>
  }

  return (
    <div className="bot-form-page">
      <div className="form-container">
        <div className="form-header">
          <Link to="/" className="back-link">
            ← Back to Dashboard
          </Link>
          <h1>{isEdit ? 'Edit Bot' : 'Create New Bot'}</h1>
        </div>

        <form onSubmit={handleSubmit} className="bot-form">
          <div className="form-section">
            <h2>Basic Information</h2>
            
            <div className="form-group">
              <label htmlFor="name">Bot Name *</label>
              <input
                id="name"
                name="name"
                type="text"
                value={formData.name}
                onChange={handleChange}
                required
                placeholder="Customer Support Bot"
              />
            </div>

            <div className="form-group">
              <label htmlFor="welcome_message">Welcome Message</label>
              <textarea
                id="welcome_message"
                name="welcome_message"
                value={formData.welcome_message || ''}
                onChange={handleChange}
                rows="3"
                placeholder="Hi! How can I help you today?"
              />
            </div>
          </div>

          <div className="form-section">
            <h2>Appearance</h2>
            
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="accent_color">Accent Color</label>
                <input
                  id="accent_color"
                  name="accent_color"
                  type="color"
                  value={formData.accent_color}
                  onChange={handleChange}
                />
              </div>

              <div className="form-group">
                <label htmlFor="position">Position</label>
                <select
                  id="position"
                  name="position"
                  value={formData.position}
                  onChange={handleChange}
                >
                  <option value="bottom-right">Bottom Right</option>
                  <option value="bottom-left">Bottom Left</option>
                  <option value="bottom-center">Bottom Center</option>
                </select>
              </div>
            </div>

            <div className="form-group">
              <label className="checkbox-label">
                <input
                  name="show_button_text"
                  type="checkbox"
                  checked={formData.show_button_text}
                  onChange={handleChange}
                />
                <span>Show button text</span>
              </label>
            </div>

            {formData.show_button_text && (
              <div className="form-group">
                <label htmlFor="button_text">Button Text</label>
                <input
                  id="button_text"
                  name="button_text"
                  type="text"
                  value={formData.button_text}
                  onChange={handleChange}
                  placeholder="Chat with us"
                />
              </div>
            )}
          </div>

          <div className="form-section">
            <h2>Knowledge Source</h2>
            
            <div className="form-group">
              <label htmlFor="source_type">Source Type</label>
              <select
                id="source_type"
                name="source_type"
                value={formData.source_type || 'url'}
                onChange={handleChange}
              >
                <option value="url">Website URL</option>
                <option value="text">Text Content</option>
                <option value="file">Upload File</option>
              </select>
            </div>

            {formData.source_type === 'file' && isEdit ? (
              <div className="form-group">
                <label htmlFor="file_upload">Upload Document (PDF, MD, TXT, DOCX, HTML)</label>
                <input
                  id="file_upload"
                  type="file"
                  onChange={handleFileChange}
                  accept=".pdf,.md,.txt,.docx,.html"
                />
                {selectedFile && (
                  <p className="file-info">Selected: {selectedFile.name}</p>
                )}
                {formData.source_content && (
                  <p className="current-file">Current: {formData.source_content}</p>
                )}
                <button
                  type="button"
                  onClick={handleFileUpload}
                  disabled={uploading || !selectedFile}
                  className="btn btn-secondary"
                  style={{ marginTop: '10px' }}
                >
                  {uploading ? 'Uploading...' : 'Upload & Ingest'}
                </button>
              </div>
            ) : formData.source_type === 'file' && !isEdit ? (
              <div className="form-group">
                <p className="info-message">💡 Click "Create Bot" below, then you'll be able to upload your file on the next page</p>
              </div>
            ) : null}

            {formData.source_type !== 'file' && (
              <div className="form-group">
                <label htmlFor="source_content">
                  {formData.source_type === 'url' ? 'URL' : 'Text Content'}
                </label>
                {formData.source_type === 'url' ? (
                  <input
                    id="source_content"
                    name="source_content"
                    type="url"
                    value={formData.source_content || ''}
                    onChange={handleChange}
                    placeholder="https://example.com/docs"
                  />
                ) : (
                  <textarea
                    id="source_content"
                    name="source_content"
                    value={formData.source_content || ''}
                    onChange={handleChange}
                    rows="6"
                    placeholder="Paste your content here..."
                  />
                )}
              </div>
            )}

            {isEdit && formData.source_content && formData.source_type !== 'file' && (
              <button
                type="button"
                onClick={handleIngest}
                disabled={ingesting}
                className="btn btn-secondary"
              >
                {ingesting ? 'Ingesting...' : 'Ingest Content'}
              </button>
            )}
          </div>

          <div className="form-section">
            <h2>Usage Limits</h2>
            
            <div className="form-group">
              <label htmlFor="message_limit">Monthly Message Limit</label>
              <input
                id="message_limit"
                name="message_limit"
                type="number"
                min="1"
                max="1000000"
                value={formData.message_limit}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="form-actions">
            <Link to="/" className="btn btn-cancel">
              Cancel
            </Link>
            <button type="submit" disabled={saving} className="btn btn-primary">
              {saving ? 'Saving...' : isEdit ? 'Save Changes' : 'Create Bot'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default BotForm
