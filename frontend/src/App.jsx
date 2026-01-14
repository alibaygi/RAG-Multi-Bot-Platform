import { useState, useEffect, useRef } from 'react'
import { Upload, Send, Loader2, FileText, Database, Trash2, MessageSquare } from 'lucide-react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './App.css'

const API_BASE_URL = 'http://localhost:8000'

function App() {
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [uploadingFiles, setUploadingFiles] = useState(false)
  const [documents, setDocuments] = useState([])
  const [stats, setStats] = useState({ total_documents: 0, total_chunks: 0 })
  const [showUpload, setShowUpload] = useState(false)
  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  useEffect(() => {
    fetchDocuments()
    fetchStats()
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const fetchDocuments = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/documents`)
      setDocuments(response.data)
    } catch (error) {
      console.error('Error fetching documents:', error)
    }
  }

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/stats`)
      setStats(response.data)
    } catch (error) {
      console.error('Error fetching stats:', error)
    }
  }

  const handleFileUpload = async (event) => {
    const files = event.target.files
    if (!files || files.length === 0) return

    setUploadingFiles(true)
    const formData = new FormData()
    
    for (let i = 0; i < files.length; i++) {
      formData.append('files', files[i])
    }

    try {
      const response = await axios.post(`${API_BASE_URL}/api/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      setMessages(prev => [...prev, {
        type: 'system',
        content: `✓ Successfully uploaded and processed ${response.data.files_processed} file(s). Created ${response.data.chunks_created} chunks.`
      }])

      fetchDocuments()
      fetchStats()
      setShowUpload(false)
    } catch (error) {
      setMessages(prev => [...prev, {
        type: 'error',
        content: `Error uploading files: ${error.response?.data?.detail || error.message}`
      }])
    } finally {
      setUploadingFiles(false)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  const handleSendMessage = async (e) => {
    e.preventDefault()
    if (!inputMessage.trim() || isLoading) return

    const userMessage = inputMessage.trim()
    setInputMessage('')
    setMessages(prev => [...prev, { type: 'user', content: userMessage }])
    setIsLoading(true)

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        message: userMessage
      })

      setMessages(prev => [...prev, {
        type: 'assistant',
        content: response.data.response,
        sources: response.data.sources
      }])
    } catch (error) {
      setMessages(prev => [...prev, {
        type: 'error',
        content: `Error: ${error.response?.data?.detail || error.message}`
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleDeleteDocument = async (filename) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/documents/${filename}`)
      fetchDocuments()
      fetchStats()
      setMessages(prev => [...prev, {
        type: 'system',
        content: `Deleted ${filename}`
      }])
    } catch (error) {
      console.error('Error deleting document:', error)
    }
  }

  return (
    <div className="app-container">
      <div className="main-card">
        {/* Header */}
        <div className="header">
          <div className="header-content">
            <MessageSquare className="header-icon" />
            <div>
              <h1>Agentic RAG Chat</h1>
              <p className="subtitle">Chat with your documents using AI</p>
            </div>
          </div>
          <div className="stats">
            <div className="stat-item">
              <Database size={16} />
              <span>{stats.total_documents} docs</span>
            </div>
            <div className="stat-item">
              <FileText size={16} />
              <span>{stats.total_chunks} chunks</span>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="content-wrapper">
          {/* Sidebar */}
          <div className="sidebar">
            <div className="sidebar-header">
              <h3>Documents</h3>
              <button 
                className="upload-btn-small"
                onClick={() => setShowUpload(!showUpload)}
              >
                <Upload size={16} />
              </button>
            </div>

            {showUpload && (
              <div className="upload-section">
                <input
                  ref={fileInputRef}
                  type="file"
                  multiple
                  onChange={handleFileUpload}
                  disabled={uploadingFiles}
                  className="file-input"
                  accept=".pdf,.docx,.md,.html,.txt,.mp3,.wav"
                />
                {uploadingFiles && (
                  <div className="uploading">
                    <Loader2 className="spinner" size={16} />
                    <span>Processing...</span>
                  </div>
                )}
              </div>
            )}

            <div className="documents-list">
              {documents.length === 0 ? (
                <p className="no-docs">No documents uploaded yet</p>
              ) : (
                documents.map((doc, index) => (
                  <div key={index} className="document-item">
                    <FileText size={16} />
                    <div className="doc-info">
                      <div className="doc-name">{doc.filename}</div>
                      <div className="doc-size">
                        {(doc.file_size / 1024).toFixed(1)} KB
                      </div>
                    </div>
                    <button
                      onClick={() => handleDeleteDocument(doc.filename)}
                      className="delete-btn"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Chat Area */}
          <div className="chat-container">
            <div className="messages-container">
              {messages.length === 0 ? (
                <div className="empty-state">
                  <MessageSquare size={48} />
                  <h2>Start a conversation</h2>
                  <p>Upload documents and ask questions about them</p>
                  <div className="example-questions">
                    <p><strong>Try asking:</strong></p>
                    <ul>
                      <li>"What is the main topic of these documents?"</li>
                      <li>"Summarize the key points"</li>
                      <li>"What are the important dates mentioned?"</li>
                    </ul>
                  </div>
                </div>
              ) : (
                <>
                  {messages.map((message, index) => (
                    <div key={index} className={`message ${message.type}`}>
                      <div className="message-content">
                        {message.type === 'assistant' ? (
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                          </ReactMarkdown>
                        ) : (
                          message.content
                        )}
                        {message.sources && message.sources.length > 0 && (
                          <div className="sources">
                            <strong>Sources:</strong>
                            {message.sources.map((source, idx) => (
                              <div key={idx} className="source-item">
                                <FileText size={12} />
                                <span>{source.source} (chunk {source.chunk_index})</span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                  {isLoading && (
                    <div className="message assistant">
                      <div className="message-content">
                        <Loader2 className="spinner" size={16} />
                        <span>Thinking...</span>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </>
              )}
            </div>

            {/* Input Form */}
            <form onSubmit={handleSendMessage} className="input-form">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Ask a question about your documents..."
                disabled={isLoading}
                className="message-input"
              />
              <button 
                type="submit" 
                disabled={isLoading || !inputMessage.trim()}
                className="send-btn"
              >
                <Send size={20} />
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
