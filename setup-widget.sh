#!/bin/bash

# RAG Chatbot Widget - Quick Setup Script
# This script helps you build and test the embeddable widget

set -e  # Exit on error

echo "🤖 RAG Chatbot Widget - Setup Script"
echo "===================================="
echo ""

# Check if we're in the right directory
if [ ! -d "widget" ]; then
    echo "❌ Error: widget directory not found!"
    echo "Please run this script from the project root directory."
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Node.js
echo "📋 Checking prerequisites..."
if ! command_exists node; then
    echo "❌ Node.js is not installed!"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

if ! command_exists npm; then
    echo "❌ npm is not installed!"
    echo "Please install npm (comes with Node.js)"
    exit 1
fi

echo "✅ Node.js $(node --version) detected"
echo "✅ npm $(npm --version) detected"
echo ""

# Install widget dependencies
echo "📦 Installing widget dependencies..."
cd widget
npm install
echo "✅ Dependencies installed"
echo ""

# Build the widget
echo "🔨 Building widget..."
npm run build
echo "✅ Widget built successfully!"
echo ""

# Check if build was successful
if [ ! -f "dist/widget.js" ]; then
    echo "❌ Build failed - dist/widget.js not found"
    exit 1
fi

# Get file size
WIDGET_SIZE=$(du -h dist/widget.js | cut -f1)
echo "📦 Widget size: $WIDGET_SIZE"
echo ""

cd ..

# Check if backend is running
echo "🔍 Checking if backend is running..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is running at http://localhost:8000"
    echo ""
    echo "🎉 Setup complete! You can now:"
    echo ""
    echo "1. Open widget/demo.html in your browser to test the widget"
    echo "2. Create a bot in the admin dashboard and get the embed code"
    echo "3. Or embed the widget on your website using the code from:"
    echo "   widget/example-embed.html"
    echo ""
    echo "📖 Documentation:"
    echo "   - Widget README: widget/README.md"
    echo "   - Quick Start: widget/QUICKSTART.md"
    echo "   - Main README: README.md"
    echo ""
else
    echo "⚠️  Backend is not running"
    echo ""
    echo "To test the widget, you need to start the multi-bot backend first:"
    echo ""
    echo "  Terminal 1 (Multi-Bot Backend):"
    echo "    python main_multibot.py"
    echo ""
    echo "  Terminal 2 (Admin Dashboard - optional):"
    echo "    cd admin && npm run dev"
    echo ""
    echo "Then:"
    echo "1. Create a bot in the admin dashboard (http://localhost:5174)"
    echo "2. Get the botId and apiKey from the admin dashboard"
    echo "3. Update widget/demo.html with your bot credentials"
    echo "4. Open widget/demo.html in your browser"
    echo ""
fi

echo "🚀 Widget is ready to use!"
echo ""
echo "Widget location: widget/dist/widget.js"
echo "Demo page: widget/demo.html"
echo "Example embed: widget/example-embed.html"
