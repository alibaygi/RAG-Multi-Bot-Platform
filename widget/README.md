# RAG Chatbot Widget

Embeddable AI-powered chatbot widget with RAG (Retrieval-Augmented Generation) capabilities.

## Features

- 🎨 Fully customizable appearance (colors, position, text)
- 🔒 Shadow DOM isolation (no CSS conflicts with host website)
- 💬 Real-time chat with your documents
- 💾 Conversation persistence via localStorage
- 📱 Responsive design (mobile & desktop)
- ⚡ Lightweight bundle (~50KB gzipped)
- 🌐 Works on any website

## Quick Start

### 1. Build the Widget

```bash
cd widget
npm install
npm run build
```

This creates `dist/widget.js` - your embeddable widget file.

### 2. Embed on Your Website

Add these two lines to any HTML page:

```html
<script src="https://your-domain.com/widget.js"></script>
<script>
  RagChatWidget.init({
    apiUrl: 'http://localhost:8000',
    accentColor: '#3B82F6',
    position: 'bottom-right',
    welcomeMessage: 'Hi! How can I help you today?',
    botName: 'AI Assistant'
  })
</script>
```

### 3. Alternative: Auto-Initialize with Data Attributes

```html
<script 
  src="https://your-domain.com/widget.js"
  data-rag-api-url="http://localhost:8000"
  data-rag-accent-color="#3B82F6"
  data-rag-position="bottom-right"
  data-rag-welcome-message="Hi! How can I help?"
  data-rag-bot-name="AI Assistant"
></script>
```

The widget will automatically initialize on page load when `data-rag-api-url` is present.

## Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `apiUrl` | string | `'http://localhost:8000'` | Backend API URL |
| `accentColor` | string | `'#3B82F6'` | Primary color (hex) |
| `position` | string | `'bottom-right'` | Position: `'bottom-right'`, `'bottom-left'`, `'bottom-center'` |
| `welcomeMessage` | string | `'Hi! How can I help you today?'` | Initial greeting |
| `botName` | string | `'AI Assistant'` | Name shown in chat header |
| `buttonText` | string | `'Chat with us'` | Button label text |
| `showButtonText` | boolean | `false` | Show/hide button text |

## Development

### Run Development Server

```bash
npm run dev
```

Opens development server with hot reload at `http://localhost:5173`

### Build for Production

```bash
npm run build
```

Outputs optimized bundle to `dist/widget.js`

### Test Locally

1. Build the widget: `npm run build`
2. Start backend: `cd ../backend && uvicorn backend.app:app --reload --port 8000`
3. Open `demo.html` in your browser

## Architecture

### Shadow DOM Isolation

The widget uses Shadow DOM to prevent CSS conflicts with the host page:

```
<div id="rag-chat-widget-root">
  #shadow-root
    <style>...</style>
    <div id="rag-chat-widget-app">
      <ChatWidget />
    </div>
</div>
```

### Component Structure

```
index.jsx                # Entry point with Shadow DOM setup
├── ChatWidget.jsx       # Main container with state management
    ├── ChatButton.jsx   # Floating launcher button
    └── ChatWindow.jsx   # Chat interface
        ├── MessageList.jsx   # Message display with auto-scroll
        └── MessageInput.jsx  # Text input with send button
```

### State Management

- **Session ID**: Generated UUID stored in localStorage
- **Messages**: Persisted to localStorage per session
- **Configuration**: Applied dynamically from init options

## API Integration

The widget communicates with your backend API:

### POST `/api/chat`

Sends messages and receives responses.

**Request:**
```json
{
  "message": "Your question here",
  "conversation_id": "session-id"
}
```

**Response:**
```json
{
  "response": "AI answer",
  "sources": [
    {
      "source": "document-name.pdf",
      "metadata": { ... }
    }
  ],
  "conversation_id": "session-id",
  "timestamp": "2026-01-14T..."
}
```

## Deployment

### Self-Hosting

1. Build the widget: `npm run build`
2. Upload `dist/widget.js` to your CDN or static hosting
3. Update the `src` attribute in your embed code

### CDN Example

```html
<script src="https://cdn.yourdomain.com/widget.js"></script>
<script>
  RagChatWidget.init({
    apiUrl: 'https://api.yourdomain.com'
  })
</script>
```

### CORS Configuration

Ensure your backend allows requests from domains where the widget is embedded:

```python
# backend/app.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specify allowed domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Browser Support

- Chrome/Edge 88+
- Firefox 78+
- Safari 14+
- Any browser with Shadow DOM and ES2020 support

## Customization Examples

### Custom Colors

```javascript
RagChatWidget.init({
  apiUrl: 'http://localhost:8000',
  accentColor: '#10B981', // Green
})
```

### Bottom-Left Position

```javascript
RagChatWidget.init({
  apiUrl: 'http://localhost:8000',
  position: 'bottom-left'
})
```

### Show Button Text

```javascript
RagChatWidget.init({
  apiUrl: 'http://localhost:8000',
  buttonText: 'Need Help?',
  showButtonText: true
})
```

## Troubleshooting

### Widget Not Showing

1. Check browser console for errors
2. Verify `widget.js` is loaded (check Network tab)
3. Ensure backend is running and accessible
4. Check CORS configuration

### Messages Not Sending

1. Verify API URL is correct
2. Check backend logs for errors
3. Ensure backend is running: `uvicorn backend.app:app --port 8000`
4. Test API directly: `curl http://localhost:8000/health`

### Styling Conflicts

The widget uses Shadow DOM for complete style isolation. If you still see conflicts:
- Ensure you're using the built `dist/widget.js`
- Clear browser cache
- Check for JavaScript errors in console

## License

MIT License - Free to use and modify

## Credits

Built with:
- React 18
- Vite 5
- Shadow DOM
- React Markdown

---

**Questions or Issues?** Check the main [README.md](../README.md) for full documentation.
