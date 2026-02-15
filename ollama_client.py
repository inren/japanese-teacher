"""
Ollama API Client
Handles LLM-based feedback generation for Japanese language learning
"""
import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b"):
        """
        Initialize Ollama client

        Args:
            base_url: Base URL of the Ollama server
            model: Model name (default: qwen2.5:7b)
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.generate_endpoint = f"{self.base_url}/api/generate"
        logger.info(f"OllamaClient initialized with base_url: {self.base_url}, model: {self.model}")

    def check_health(self) -> bool:
        """Check if Ollama server is reachable"""
        try:
            health_url = f"{self.base_url}/api/tags"
            logger.info(f"Checking Ollama health at: {health_url}")
            response = requests.get(health_url, timeout=5)
            logger.info(f"Health check response: {response.status_code}")
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama server health check failed: {e}")
            return False

    def generate_feedback(self, japanese_text: str) -> Optional[str]:
        """
        Generate detailed feedback for Japanese text

        Args:
            japanese_text: Japanese text to analyze

        Returns:
            Detailed feedback or None if failed
        """
        if not self.check_health():
            logger.error("Ollama server not reachable")
            return None

        prompt = self._build_feedback_prompt(japanese_text)

        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9
                }
            }

            response = requests.post(
                self.generate_endpoint,
                json=payload,
                timeout=180  # Increased timeout for 7B model generation
            )

            if response.status_code == 200:
                result = response.json()
                feedback = result.get('response', '').strip()
                logger.info(f"Feedback generated successfully (length: {len(feedback)})")
                return feedback
            else:
                logger.error(f"Feedback generation failed: {response.status_code} - {response.text}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during feedback generation: {e}")
            return None

    def _build_feedback_prompt(self, japanese_text: str) -> str:
        """Build detailed prompt for Japanese language feedback"""
        return f"""Du bist ein erfahrener Japanisch-Lehrer. Analysiere folgenden japanischen Text detailliert:

Text: {japanese_text}

Bitte gib detailliertes Feedback in folgenden Kategorien:

1. **Grammatik**: Identifiziere grammatikalische Strukturen, erkläre deren Verwendung und korrigiere Fehler falls vorhanden.

2. **Vokabeln**: Erkläre wichtige Vokabeln, deren Bedeutung und typische Verwendungskontexte.

3. **Höflichkeitsformen**: Analysiere die verwendeten Höflichkeitsstufen (keigo, teineigo, etc.) und gib Hinweise zur angemessenen Verwendung.

4. **Korrekturen**: Falls Fehler vorhanden sind, biete korrigierte Versionen mit Erklärungen an.

5. **Deutsche Übersetzung**: Übersetze den Text ins Deutsche zur Kontrolle.

Strukturiere dein Feedback klar und lernfreundlich."""

    def pull_model(self) -> bool:
        """
        Pull the model if not available

        Returns:
            True if successful, False otherwise
        """
        try:
            payload = {"name": self.model}
            response = requests.post(
                f"{self.base_url}/api/pull",
                json=payload,
                timeout=300
            )
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"Model pull failed: {e}")
            return False
