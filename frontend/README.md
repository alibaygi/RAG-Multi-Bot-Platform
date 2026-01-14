# Frontend - Agentic RAG Chat UI

Modern React application for chatting with your documents.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 🎨 Features

- ✅ Beautiful gradient UI design
- ✅ Real-time document upload
- ✅ Chat interface with streaming responses
- ✅ Source citations for answers
- ✅ Document management sidebar
- ✅ Responsive design
- ✅ Loading states and animations

## 🏗️ Tech Stack

- **React 18** - UI library
- **Vite** - Build tool & dev server
- **Axios** - HTTP client
- **Lucide React** - Icon library
- **CSS3** - Styling with gradients & animations

## 📁 Structure

```
src/
├── App.jsx         # Main application component
├── App.css         # Styles
├── main.jsx        # Entry point
└── index.css       # Global styles
```

## 🔧 Configuration

### Change Backend URL

Edit `vite.config.js`:

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',  // Change this
    changeOrigin: true,
  }
}
```

### Change Dev Server Port

Edit `vite.config.js`:

```javascript
server: {
  port: 5173,  // Change this
}
```

## 🎨 Customization

### Colors

Edit the gradient in `src/index.css`:

```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Supported File Types

Currently supports:
- Documents: PDF, DOCX, MD, HTML, TXT
- Audio: MP3, WAV

To add more, update the `accept` attribute in `App.jsx`:

```jsx
accept=".pdf,.docx,.md,.html,.txt,.mp3,.wav"
```

## 🐛 Troubleshooting

### CORS Errors

Make sure backend has correct CORS settings in `backend/app.py`:

```python
allow_origins=["http://localhost:5173"]
```

### API Connection Failed

1. Check backend is running on port 8000
2. Check proxy configuration in `vite.config.js`
3. Verify API base URL in `App.jsx`

## 📚 Learn More

- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [Axios Documentation](https://axios-http.com/)
