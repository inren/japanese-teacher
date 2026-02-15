#!/bin/bash
# Stop Script for Japanese Teacher Project
# Stops Docker containers gracefully

echo "=========================================="
echo "Japanese Teacher - Stop Script"
echo "=========================================="

echo "🛑 Stopping Docker containers..."
docker-compose down

if [ $? -eq 0 ]; then
    echo "✅ Containers stopped successfully"
else
    echo "❌ Error stopping containers"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ All services stopped"
echo "=========================================="
echo ""
echo "To start again:"
echo "  ./start.sh"
echo ""
echo "To rebuild (e.g., after updates):"
echo "  ./build.sh"
echo ""
