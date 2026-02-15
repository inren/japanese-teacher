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

# Initialize clients
WHISPER_URL = os.getenv("WHISPER_URL", "http://whisper:8000")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")

whisper_client = WhisperClient(base_url=WHISPER_URL)
ollama_client = OllamaClient(base_url=OLLAMA_URL, model="qwen2.5:3b")

def process_audio(audio_input):
    if audio_input is None:
        return "", "", "", "⚠️ Keine Audioaufnahme vorhanden."

    try:
        if isinstance(audio_input, tuple):
            sample_rate, audio_data = audio_input
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_audio:
                import soundfile as sf
                sf.write(temp_audio.name, audio_data, sample_rate)
                audio_path = temp_audio.name
        elif isinstance(audio_input, str):
            audio_path = audio_input
        else:
            return "", "", "", "⚠️ Unbekanntes Audioformat"

        # Step 1: Transcribe
        transcribed_text = whisper_client.transcribe(audio_path, language="ja")
        if not transcribed_text:
            return "", "", "", "⚠️ Keine Sprache erkannt."

        # Step 2: Feedback
        feedback = ollama_client.generate_feedback(transcribed_text)
        if feedback is None:
            return transcribed_text, "", "", "❌ LLM-Server Fehler."

        # Clean up
        if isinstance(audio_input, tuple) and os.path.exists(audio_path):
            os.unlink(audio_path)

        return transcribed_text, feedback, feedback, "✅ Analyse abgeschlossen!"

    except Exception as e:
        logger.error(f"Error: {e}")
        return "", "", "", f"❌ Fehler: {str(e)}"

def check_system_status():
    whisper_status = "✅ Online" if whisper_client.check_health() else "❌ Offline"
    ollama_status = "✅ Online" if ollama_client.check_health() else "❌ Offline"
    return f"### System Status\n- **Whisper Server**: {whisper_status}\n- **Ollama Server**: {ollama_status}"

# Build UI - Klassische Syntax für maximale Kompatibilität
with gr.Blocks(title="Japanese Teacher") as app:
    gr.Markdown("# 🇯🇵 Japanese Teacher - Interaktiver KI-Sprachlehrer")

    # --- 1. SYSTEM STATUS DIREKT UNTER DER ÜBERSCHRIFT ---
    with gr.Accordion("🔧 System-Status", open=False):
        system_status = gr.Markdown()
        check_status_btn = gr.Button("Status aktualisieren", size="sm")
        check_status_btn.click(fn=check_system_status, outputs=system_status)

    gr.Markdown("---")

    with gr.Row():
        # --- 2. LINKE SPALTE (Input, Status & Transkription) ---
        with gr.Column(scale=1):
            gr.Markdown("### 🎤 Audio-Eingabe")
            audio_input = gr.Audio(
                sources=["microphone", "upload"],
                type="filepath",
                label="Audio Aufnahme/Upload"
            )
            process_btn = gr.Button("🚀 Analysieren", variant="primary")

            status_output = gr.Textbox(label="Status", interactive=False)

            gr.Markdown("### 📝 Transkription")
            transcription_output = gr.Textbox(
                label="Japanischer Text",
                placeholder="Erscheint hier...",
                lines=5,
                interactive=False
            )

        # --- 3. RECHTE SPALTE (Feedback) ---
        with gr.Column(scale=2):
            gr.Markdown("### 🤖 KI Feedback")
            feedback_display = gr.Markdown(value="*Feedback erscheint nach der Analyse...*")

            # Accordion für den Text zum Kopieren (Manuelles Markieren & Kopieren)
            with gr.Accordion("📋 Feedback Text (Roh)", open=False):
                feedback_copy_raw = gr.Textbox(
                    label="Text zum Markieren & Kopieren",
                    interactive=False,
                    lines=10
                )

    # Event Mapping
    process_btn.click(
        fn=process_audio,
        inputs=[audio_input],
        outputs=[
            transcription_output,
            feedback_display,
            feedback_copy_raw,
            status_output
        ]
    )

    # Initialer Status beim Laden
    app.load(fn=check_system_status, outputs=system_status)

if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860)