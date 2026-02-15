#!/bin/bash
# Build Script for Japanese Teacher Project
# Initializes Docker containers and pulls required models

set -e  # Exit on error

echo "=========================================="
echo "Japanese Teacher - Build Script"
echo "=========================================="

# Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed or not in PATH"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed or not in PATH"
    exit 1
fi

echo "✅ Docker and docker-compose found"

# Set volume path (can be overridden with environment variable)
export VOLUME_PATH="${VOLUME_PATH:-/opt/data/docker/volumes/japan_lehrer}"

echo "📁 Volume path: $VOLUME_PATH"

# Create volume directories if they don't exist
echo "📂 Creating volume directories..."
mkdir -p "$VOLUME_PATH/audio"
mkdir -p "$VOLUME_PATH/data"
mkdir -p "$VOLUME_PATH/logs"

echo "✅ Volume directories created"

# Pull Docker images
echo "🐳 Pulling Docker images..."
docker-compose pull

echo "✅ Docker images pulled"

# Build Gradio container
echo "🔨 Building Gradio container..."
docker-compose build --no-cache gradio

echo "✅ Gradio container built"

# Start containers
echo "🚀 Starting containers..."
docker-compose up -d

echo "⏳ Waiting for Ollama container to be ready..."
sleep 10

# Pull Qwen 2.5 model
echo "📥 Pulling Qwen 2.5:3b model (this may take several minutes)..."
docker exec japanese_teacher_ollama ollama pull qwen2.5:3b

if [ $? -eq 0 ]; then
    echo "✅ Qwen 2.5:3b model pulled successfully"
else
    echo "⚠️ Warning: Failed to pull Qwen model. You may need to pull it manually."
fi

echo ""
echo "=========================================="
echo "✅ Build completed successfully!"
echo "=========================================="
echo ""
echo "Container Status:"
docker-compose ps
echo ""
echo "🌐 Access the application:"
echo "  Gradio Web Interface: http://localhost:7860"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop containers:"
echo "  ./stop.sh"
echo ""
