"""
Japanese Teacher - Gradio Web Interface
Interactive AI-powered Japanese language learning application
"""
import gradio as gr
import logging
import tempfile
import os
from pathlib import Path

from whisper_client import WhisperClient
from ollama_client import OllamaClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize clients with environment variable support for container networking
WHISPER_URL = os.getenv("WHISPER_URL", "http://whisper:8000")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")

whisper_client = WhisperClient(base_url=WHISPER_URL)
# Using 3B model for better laptop performance (was 7B)
ollama_client = OllamaClient(base_url=OLLAMA_URL, model="qwen2.5:3b")

logger.info(f"Whisper URL: {WHISPER_URL}")
logger.info(f"Ollama URL: {OLLAMA_URL}")


def process_audio(audio_input):
    """
    Process audio input: transcribe and generate feedback

    Args:
        audio_input: Audio input from Gradio (tuple with sample_rate and audio_data or file path)

    Returns:
        tuple: (transcribed_text, feedback, status_message)
    """
    if audio_input is None:
        return "", "", "⚠️ Keine Audioaufnahme vorhanden. Bitte nehmen Sie Audio auf oder laden Sie eine Datei hoch."

    try:
        # Handle different Gradio audio input formats
        if isinstance(audio_input, tuple):
            # Audio recorded via microphone: (sample_rate, audio_data)
            sample_rate, audio_data = audio_input

            # Save to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_audio:
                import soundfile as sf
                sf.write(temp_audio.name, audio_data, sample_rate)
                audio_path = temp_audio.name
        elif isinstance(audio_input, str):
            # Audio uploaded as file
            audio_path = audio_input
        else:
            return "", "", "⚠️ Unbekanntes Audioformat"

        logger.info(f"Processing audio file: {audio_path}")

        # Verify file exists before processing
        if not os.path.exists(audio_path):
            logger.error(f"Audio file does not exist: {audio_path}")
            return "", "", "❌ Audiodatei nicht gefunden. Bitte versuchen Sie es erneut."

        # Step 1: Transcribe with Whisper
        status_msg = "🎤 Transkribiere Audio..."
        transcribed_text = whisper_client.transcribe(audio_path, language="ja")

        if transcribed_text is None:
            error_msg = "❌ Whisper-Server nicht erreichbar. Bitte prüfen Sie den Container-Status."
            logger.error(error_msg)
            return "", "", error_msg

        if not transcribed_text:
            return "", "", "⚠️ Keine Sprache erkannt. Bitte versuchen Sie es erneut."

        # Step 2: Generate feedback with Ollama
        status_msg = "🤖 Generiere Feedback..."
        feedback = ollama_client.generate_feedback(transcribed_text)

        if feedback is None:
            error_msg = "❌ LLM-Server nicht erreichbar. Bitte prüfen Sie den Ollama-Container."
            logger.error(error_msg)
            return transcribed_text, "", error_msg

        # Success
        status_msg = "✅ Analyse abgeschlossen!"
        logger.info("Processing completed successfully")

        # Clean up temporary file
        if isinstance(audio_input, tuple) and os.path.exists(audio_path):
            os.unlink(audio_path)

        return transcribed_text, feedback, status_msg

    except Exception as e:
        error_msg = f"❌ Fehler bei der Verarbeitung: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return "", "", error_msg


def check_system_status():
    """Check status of backend services"""
    whisper_status = "✅ Online" if whisper_client.check_health() else "❌ Offline"
    ollama_status = "✅ Online" if ollama_client.check_health() else "❌ Offline"

    status_report = f"""
### System Status

- **Whisper Server**: {whisper_status}
- **Ollama Server**: {ollama_status}

Wenn Services offline sind, starten Sie die Container mit `./start.sh`
"""
    return status_report


# Build Gradio Interface
with gr.Blocks(title="Japanese Teacher - KI Sprachlehrer", theme=gr.themes.Soft()) as app:
    gr.Markdown("""
    # 🇯🇵 Japanese Teacher - Interaktiver KI-Sprachlehrer

    Nehmen Sie japanische Sätze auf oder laden Sie Audio hoch. Die KI transkribiert und analysiert Ihre Aussprache mit detailliertem Feedback.
    """)

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 🎤 Audio-Eingabe")
            audio_input = gr.Audio(
                sources=["microphone", "upload"],
                type="filepath",
                label="Audio aufnehmen oder hochladen",
                format="wav"
            )
            process_btn = gr.Button("🚀 Analysieren", variant="primary", size="lg")
            status_output = gr.Textbox(label="Status", interactive=False, lines=2)

        with gr.Column(scale=2):
            gr.Markdown("### 📝 Transkription & Feedback")

            with gr.Tab("Transkription"):
                transcription_output = gr.Textbox(
                    label="Japanischer Text",
                    placeholder="Die Transkription erscheint hier...",
                    lines=4,
                    interactive=False
                )

            with gr.Tab("Feedback"):
                feedback_output = gr.Markdown(
                    value="Das detaillierte Feedback erscheint hier...",
                )

    gr.Markdown("---")

    with gr.Accordion("🔧 System-Status", open=False):
        system_status = gr.Markdown()
        check_status_btn = gr.Button("Status prüfen")
        check_status_btn.click(fn=check_system_status, outputs=system_status)

    # Connect process button
    process_btn.click(
        fn=process_audio,
        inputs=[audio_input],
        outputs=[transcription_output, feedback_output, status_output]
    )

    # Load initial system status
    app.load(fn=check_system_status, outputs=system_status)


if __name__ == "__main__":
    logger.info("Starting Japanese Teacher Application...")

    # Check if services are available
    if not whisper_client.check_health():
        logger.warning("Whisper server is not reachable at startup")

    if not ollama_client.check_health():
        logger.warning("Ollama server is not reachable at startup")

    # Launch Gradio app
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
