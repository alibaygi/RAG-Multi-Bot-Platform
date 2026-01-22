/**
 * RAG Chatbot Widget Entry Point
 *
 * Usage:
 * <script src="https://your-domain.com/widget.js"></script>
 * <script>
 *   RagChatWidget.init({
 *     apiUrl: 'http://localhost:8000',
 *     accentColor: '#3B82F6',
 *     position: 'bottom-right',
 *     welcomeMessage: 'Hi! How can I help you today?',
 *     botName: 'AI Assistant'
 *   })
 * </script>
 */

import ReactDOM from 'react-dom/client'
import ChatWidget from './components/ChatWidget'

let widgetRoot = null
let widgetContainer = null
let shadowRoot = null

/**
 * Initialize the widget with Shadow DOM isolation
 */
function init(config = {}) {
  const defaultConfig = {
    apiUrl: 'http://localhost:8000',
    accentColor: '#3B82F6',
    position: 'bottom-right',
    welcomeMessage: 'Hi! How can I help you today?',
    botName: 'AI Assistant',
    buttonText: 'Chat with us',
    showButtonText: false,
  }

  if (!config.botId || !config.apiKey) {
    console.error('RagChatWidget: botId and apiKey are required')
    return
  }

  const finalConfig = { ...defaultConfig, ...config }

  // Clean up existing widget if any
  destroy()

  // Create container element
  widgetContainer = document.createElement('div')
  widgetContainer.id = 'rag-chat-widget-root'
  document.body.appendChild(widgetContainer)

  // Create Shadow DOM for style isolation
  shadowRoot = widgetContainer.attachShadow({ mode: 'open' })

  // Create mount point inside shadow root
  const mountPoint = document.createElement('div')
  mountPoint.id = 'rag-chat-widget-app'
  shadowRoot.appendChild(mountPoint)

  // Add base styles to shadow DOM
  const style = document.createElement('style')
  style.textContent = `
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    #rag-chat-widget-app {
      all: initial;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }

    /* Scrollbar styling */
    ::-webkit-scrollbar {
      width: 8px;
    }

    ::-webkit-scrollbar-track {
      background: #f1f1f1;
    }

    ::-webkit-scrollbar-thumb {
      background: #c1c1c1;
      border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
      background: #a8a8a8;
    }
  `
  shadowRoot.appendChild(style)

  // Render React app inside shadow root
  widgetRoot = ReactDOM.createRoot(mountPoint)
  widgetRoot.render(<ChatWidget config={finalConfig} />)

  console.log('RagChatWidget initialized:', finalConfig)
}

/**
 * Destroy the widget and clean up
 */
function destroy() {
  if (!widgetRoot && !widgetContainer) {
    return
  }

  if (widgetRoot) {
    widgetRoot.unmount()
    widgetRoot = null
  }

  if (widgetContainer && widgetContainer.parentNode) {
    widgetContainer.parentNode.removeChild(widgetContainer)
    widgetContainer = null
  }

  shadowRoot = null
}

// Expose global API
window.RagChatWidget = {
  init,
  destroy,
}

// Auto-initialize if data attributes are present on script tag
document.addEventListener('DOMContentLoaded', () => {
  const scriptTag = document.querySelector('script[data-rag-api-url]')

  if (scriptTag) {
    const apiUrl = scriptTag.getAttribute('data-rag-api-url')
    const accentColor = scriptTag.getAttribute('data-rag-accent-color')
    const position = scriptTag.getAttribute('data-rag-position')
    const welcomeMessage = scriptTag.getAttribute('data-rag-welcome-message')
    const botName = scriptTag.getAttribute('data-rag-bot-name')

    const config = {}
    if (apiUrl) config.apiUrl = apiUrl
    if (accentColor) config.accentColor = accentColor
    if (position) config.position = position
    if (welcomeMessage) config.welcomeMessage = welcomeMessage
    if (botName) config.botName = botName

    if (apiUrl) {
      init(config)
    }
  }
})
