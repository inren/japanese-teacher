# Dockerfile for Japanese Teacher Gradio Application
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for audio processing
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY whisper_client.py .
COPY ollama_client.py .
COPY app.py .

# Create directory for temporary audio files
RUN mkdir -p /tmp/audio

# Expose Gradio port
EXPOSE 7860

# Environment variables for container URLs (can be overridden in docker-compose)
ENV WHISPER_URL=http://whisper:8000
ENV OLLAMA_URL=http://ollama:11434

# Run Gradio app
CMD ["python", "app.py"]
