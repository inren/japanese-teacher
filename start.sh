#!/bin/bash
# Start Script for Japanese Teacher Project
# Starts Docker containers and optionally the Gradio app

set -e

echo "=========================================="
echo "Japanese Teacher - Start Script"
echo "=========================================="

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Error: Docker is not running"
    exit 1
fi

# Set volume path
export VOLUME_PATH="${VOLUME_PATH:-/opt/data/docker/volumes/japan_lehrer}"

echo "🚀 Starting Docker containers..."
docker-compose up -d

echo "⏳ Waiting for services to be ready..."
sleep 5

# Check container status
echo ""
echo "Container Status:"
docker-compose ps

# Check service health
echo ""
echo "🔍 Checking service health..."

# Check Whisper
if curl -s http://localhost:9000/health &> /dev/null; then
    echo "✅ Whisper server is running"
else
    echo "⚠️ Whisper server is not responding (may still be starting up)"
fi

# Check Ollama
if curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "✅ Ollama server is running"
else
    echo "⚠️ Ollama server is not responding (may still be starting up)"
fi

# Check Gradio
if curl -s http://localhost:7860 &> /dev/null; then
    echo "✅ Gradio app is running"
else
    echo "⚠️ Gradio app is not responding (may still be starting up)"
fi

echo ""
echo "=========================================="
echo "✅ Containers started successfully!"
echo "=========================================="
echo ""
echo "🌐 Access the application:"
echo "  Gradio Web Interface: http://localhost:7860"
echo ""
echo "📊 View logs:"
echo "  docker-compose logs -f"
echo "  docker-compose logs -f gradio"
echo ""
echo "🛑 Stop containers:"
echo "  ./stop.sh"
echo ""
