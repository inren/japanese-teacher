"""
Whisper API Client
Handles audio transcription via faster-whisper GPU container
"""
import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WhisperClient:
    def __init__(self, base_url: str = "http://localhost:9000"):
        """
        Initialize Whisper client

        Args:
            base_url: Base URL of the faster-whisper server
        """
        self.base_url = base_url.rstrip('/')
        self.transcribe_endpoint = f"{self.base_url}/v1/audio/transcriptions"
        logger.info(f"WhisperClient initialized with base_url: {self.base_url}, transcribe endpoint: {self.transcribe_endpoint}")

    def check_health(self) -> bool:
        """Check if Whisper server is reachable"""
        try:
            health_url = f"{self.base_url}/health"
            logger.info(f"Checking Whisper health at: {health_url}")
            response = requests.get(health_url, timeout=5)
            logger.info(f"Health check response: {response.status_code}")
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"Whisper server health check failed: {e}")
            return False

    def transcribe(self, audio_file_path: str, language: str = "ja") -> Optional[str]:
        """
        Transcribe audio file to text

        Args:
            audio_file_path: Path to audio file (WAV preferred)
            language: Language code (default: 'ja' for Japanese)

        Returns:
            Transcribed text or None if failed
        """
        if not self.check_health():
            logger.error("Whisper server not reachable")
            return None

        try:
            logger.info(f"Transcribing to: {self.transcribe_endpoint}")
            with open(audio_file_path, 'rb') as audio_file:
                files = {'file': ('audio.wav', audio_file, 'audio/wav')}
                data = {
                    'language': language,
                    'response_format': 'json'
                }

                response = requests.post(
                    self.transcribe_endpoint,
                    files=files,
                    data=data,
                    timeout=120  # Increased timeout for large-v3 model
                )
                logger.info(f"Transcription response status: {response.status_code}")

                if response.status_code == 200:
                    result = response.json()
                    text = result.get('text', '').strip()
                    logger.info(f"Transcription successful: {text}")
                    return text
                else:
                    logger.error(f"Transcription failed: {response.status_code} - {response.text}")
                    return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Whisper API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during transcription: {e}")
            return None
