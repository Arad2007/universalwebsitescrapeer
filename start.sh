
#!/bin/bash

echo "🚀 Starting Universal Website Scraper..."

# Kill any existing server on port 8000
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
sleep 2

# Navigate to project directory
cd /Users/alok0720/Desktop/universalwebsiteviewer

# Start the server using Python module
echo "🔧 Starting server..."
python3 -m app.main > server.log 2>&1 &

SERVER_PID=$!
echo "Server PID: $SERVER_PID"

# Wait for server to start
sleep 5

# Test if server is running
if curl -s http://localhost:8000/healthz > /dev/null; then
    echo "✅ Server is running successfully on http://localhost:8000"
    echo "📖 Open http://localhost:8000 in your browser"
    echo "🔍 Or test with: curl -X POST 'http://localhost:8000/scrape' -H 'Content-Type: application/json' -d '{\"url\": \"https://example.com\"}'"
    echo "🛑 To stop: kill $SERVER_PID"
    echo "📋 Check logs: tail -f server.log"
else
    echo "❌ Server failed to start. Check server.log for details."
    echo "📋 Last few lines of server.log:"
    tail -10 server.log
fi
