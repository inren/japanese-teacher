# 🇯🇵 Japanese Teacher - Interaktiver KI-Sprachlehrer

Ein containerisierter, KI-gestützter Sprachlehrer für Japanisch mit Speech-to-Text, LLM-Feedback und Web-Interface.

## 📋 Inhaltsverzeichnis

- [Projektziel](#projektziel)
- [Features](#features)
- [Architektur](#architektur)
- [Technologie-Stack](#technologie-stack)
- [Installation](#installation)
- [Verwendung](#verwendung)
- [Projekt-Struktur](#projekt-struktur)
- [Konfiguration](#konfiguration)
- [Entwicklung](#entwicklung)
- [TODO](#todo)

---

## 🎯 Projektziel

Entwicklung eines interaktiven KI-Sprachlehrers für Japanisch, der:
- Gesprochenes Japanisch transkribiert (Speech-to-Text)
- Detailliertes linguistisches Feedback generiert (Grammatik, Vokabeln, Höflichkeitsformen)
- Deutsche Übersetzungen zur Kontrolle bereitstellt
- Vollständig containerisiert läuft (Docker Stack)

**Aktueller Stand:** Option C - Vollständiger KI-Lehrer mit Feedback
**Geplant:** Option D - Dialog-Trainer mit interaktiver Konversation

---

## ✨ Features

### Implementiert ✅

- **🎤 Audio-Aufnahme:** Mikrofonaufnahme direkt im Browser oder Upload von Audio-Dateien (WAV-Format bevorzugt)
- **🗣️ Speech-to-Text:** Japanische Spracherkennung via Whisper (large-v3 Modell, GPU-beschleunigt)
- **🤖 KI-Feedback:** Detaillierte Analyse durch Qwen 2.5 (7B) mit:
  - Grammatik-Analyse und Korrekturen
  - Vokabel-Erklärungen mit Kontexten
  - Höflichkeitsformen-Bewertung (keigo, teineigo)
  - Deutsche Übersetzung
- **🌐 Web-Interface:** Gradio-basiertes UI mit Tabs für Transkription und Feedback
- **🐳 Docker-Stack:** Vollständig containerisiert (Whisper, Ollama, Gradio)
- **💾 Persistente Daten:** Volume-Mapping für Audio-Dateien, Logs und Modelle
- **🔍 Health-Checks:** Automatische Service-Status-Prüfung im Interface

---

## 🏗️ Architektur

### Workflow

```
┌─────────────────┐
│   Web-Browser   │
│  (localhost:7860)│
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  Gradio App     │  Container: japanese_teacher_gradio
│  (Python 3.11)  │  Port: 7860
└────────┬────────┘
         │
    ┌────┴──────────────┐
    │                   │
    ▼                   ▼
┌──────────┐      ┌──────────┐
│ Whisper  │      │  Ollama  │
│  (GPU)   │      │  (GPU)   │
│ Port 9000│      │Port 11434│
└──────────┘      └──────────┘
     │                  │
     └──────┬───────────┘
            ▼
    japanese_teacher_network
```

### Datenfluss

1. **Audio-Eingabe:** Nutzer nimmt Japanisch auf oder lädt Audio-Datei hoch
2. **Transkription:** Gradio sendet Audio an Whisper-Container → Japanischer Text
3. **Feedback-Generierung:** Text wird an Ollama/Qwen gesendet → Detaillierte Analyse
4. **Darstellung:** Transkription + Feedback werden im Web-Interface angezeigt

---

## 🛠️ Technologie-Stack

| Komponente | Technologie | Version | Zweck |
|------------|-------------|---------|-------|
| **Speech-to-Text** | Faster Whisper | large-v3 | Japanische Spracherkennung (GPU) |
| **LLM** | Ollama + Qwen 2.5 | 7B | Linguistisches Feedback |
| **Web-Framework** | Gradio | ≥4.0 | Browser-Interface |
| **Backend** | Python | 3.11 | Anwendungslogik |
| **Container** | Docker + Docker Compose | latest | Orchestrierung |
| **Audio-Verarbeitung** | soundfile, pydub | latest | Audio-Handling |
| **GPU-Support** | CUDA (NVIDIA) | - | Hardware-Beschleunigung |

---

## 📦 Installation

### Voraussetzungen

- **Docker** und **Docker Compose** installiert
- **NVIDIA GPU** mit CUDA-Support (für GPU-beschleunigte Container)
- **WSL 2** (Windows Subsystem for Linux) für Windows-Nutzer
- Mindestens **16 GB RAM** und **20 GB freier Speicher**

### Schritt 1: Repository klonen

```bash
git clone <repository-url>
cd japanese-teacher
```

### Schritt 2: Volume-Pfad konfigurieren (optional)

Standardmäßig werden Daten unter `/opt/data/docker/volumes/japan_lehrer/` gespeichert.

Zum Ändern des Pfads:

```bash
export VOLUME_PATH="/dein/eigener/pfad"
```

### Schritt 3: Projekt bauen

```bash
chmod +x build.sh start.sh stop.sh
./build.sh
```

**Was passiert:**
- Docker-Images werden gepullt (Whisper, Ollama)
- Gradio-Container wird gebaut
- Container werden gestartet
- Qwen 2.5:7b Modell wird heruntergeladen (~4.7 GB)
- Volume-Verzeichnisse werden erstellt

⏱️ **Dauer:** 10-20 Minuten (abhängig von Internet-Geschwindigkeit)

---

## 🚀 Verwendung

### Container starten

```bash
./start.sh
```

**Ausgabe:**
```
✅ Whisper server is running
✅ Ollama server is running
✅ Gradio app is running
```

### Web-Interface öffnen

Browser öffnen: **http://localhost:7860**

### Japanisch lernen

1. **Audio aufnehmen:**
   - Auf "Mikrofon"-Button klicken
   - Japanischen Satz sprechen
   - Aufnahme beenden

2. **Oder Audio hochladen:**
   - "Datei hochladen" wählen
   - WAV/MP3/M4A-Datei auswählen

3. **Analysieren:**
   - Button "🚀 Analysieren" klicken
   - Transkription erscheint im Tab "Transkription"
   - Feedback erscheint im Tab "Feedback"

### Container stoppen

```bash
./stop.sh
```

### Logs anzeigen

```bash
# Alle Container
docker-compose logs -f

# Nur Gradio
docker-compose logs -f gradio

# Nur Whisper
docker-compose logs -f whisper

# Nur Ollama
docker-compose logs -f ollama
```

---

## 📁 Projekt-Struktur

```
japanese-teacher/
├── app.py                  # Gradio Web-Interface (Hauptanwendung)
├── whisper_client.py       # API-Client für Whisper-Container
├── ollama_client.py        # API-Client für Ollama-Container
├── requirements.txt        # Python-Dependencies
├── Dockerfile              # Container-Definition für Gradio-App
├── docker-compose.yml      # Orchestrierung aller Container
├── build.sh                # Build-Script (WSL)
├── start.sh                # Start-Script (WSL)
├── stop.sh                 # Stop-Script (WSL)
└── README.md               # Dokumentation
```

### Volume-Struktur (Host)

```
/opt/data/docker/volumes/japan_lehrer/
├── audio/          # Temporäre Audio-Dateien
├── data/           # Ollama-Daten (Kontext, Feedback-History)
└── logs/           # Anwendungs-Logs
```

---

## ⚙️ Konfiguration

### Environment-Variablen

Anpassbar in `docker-compose.yml`:

```yaml
# Gradio-Container
environment:
  - WHISPER_URL=http://whisper:8000    # Whisper-Service-URL
  - OLLAMA_URL=http://ollama:11434     # Ollama-Service-URL

# Whisper-Container
environment:
  - WHISPER_MODEL=large-v3             # Whisper-Modell
  - WHISPER_LANGUAGE=ja                # Sprache (Japanisch)

# Ollama-Container
environment:
  - OLLAMA_HOST=0.0.0.0                # Bind-Address
```

### Ports ändern

In `docker-compose.yml`:

```yaml
services:
  gradio:
    ports:
      - "8080:7860"  # Host-Port:Container-Port
  whisper:
    ports:
      - "9001:8000"
  ollama:
    ports:
      - "11435:11434"
```

### Anderes LLM-Modell verwenden

In `ollama_client.py` ändern:

```python
ollama_client = OllamaClient(
    base_url=OLLAMA_URL,
    model="qwen2.5:14b"  # Größeres Modell
)
```

Dann Modell manuell pullen:

```bash
docker exec japanese_teacher_ollama ollama pull qwen2.5:14b
```

---

## 🔧 Entwicklung

### Lokale Entwicklung (ohne Docker)

1. **Python-Umgebung einrichten:**

```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

2. **Container extern starten:**

```bash
./start.sh  # Startet nur Whisper + Ollama
```

3. **Gradio-App lokal starten:**

```bash
python app.py
```

### Neue Dependencies hinzufügen

1. In `requirements.txt` ergänzen
2. Container neu bauen:

```bash
docker-compose build gradio
docker-compose up -d
```

### API-Endpoints testen

**Whisper Health-Check:**
```bash
curl http://localhost:9000/health
```

**Ollama Health-Check:**
```bash
curl http://localhost:11434/api/tags
```

**Whisper Transkription (manuell):**
```bash
curl -X POST http://localhost:9000/asr \
  -F "audio_file=@test.wav" \
  -F "language=ja"
```

---

## 📝 TODO

### Kurzfristig (Option C - Verbesserungen)

- [ ] **Audio-Format-Konvertierung:** Automatische Konvertierung von M4A/MP3 zu WAV via ffmpeg
- [ ] **Fehler-Handling verbessern:** Bessere User-Feedback-Meldungen bei API-Timeouts
- [ ] **Feedback-Export:** Download-Button für Transkription + Feedback als TXT/PDF
- [ ] **Session-History:** Speicherung und Anzeige vorheriger Transkriptionen
- [ ] **Performance-Monitoring:** Metriken für Transkriptions- und Feedback-Zeiten
- [ ] **Whisper-Modell-Auswahl:** Dropdown zur Laufzeit-Auswahl (tiny, base, large-v3)
- [ ] **Multi-Language-Support:** Deutsch als Transkriptions-Sprache für Tests

### Mittelfristig (Option D - Dialog-Trainer)

- [ ] **TTS Integration:** Text-to-Speech für KI-Antworten (z.B. Coqui TTS)
- [ ] **Kontext-Management:** Session-basierte Konversationen mit Verlauf
- [ ] **Dialog-Szenarien:** Vordefinierte Gesprächssituationen (Restaurant, Einkaufen, etc.)
- [ ] **Aussprache-Bewertung:** Phonetische Analyse der Audioaufnahmen
- [ ] **Gamification:** Punktesystem, Level, Achievements

### Langfristig

- [ ] **Multi-User-Support:** User-Accounts und individueller Lernfortschritt
- [ ] **Mobile App:** React Native oder Flutter Frontend
- [ ] **Vokabel-Trainer:** Integriertes SRS (Spaced Repetition System)
- [ ] **Community-Features:** Teilen von Transkriptionen, Leaderboards
- [ ] **API-Dokumentation:** OpenAPI/Swagger für externe Integrationen

---

## 📄 Lizenz

[Lizenz hier einfügen, z.B. MIT]

---

## 🤝 Mitwirken

Contributions sind willkommen! Bitte:

1. Fork das Repository
2. Feature-Branch erstellen (`git checkout -b feature/AmazingFeature`)
3. Änderungen committen (`git commit -m 'Add AmazingFeature'`)
4. Branch pushen (`git push origin feature/AmazingFeature`)
5. Pull Request öffnen

---

## 📧 Kontakt

[Kontaktinformationen hier einfügen]

---

## 🙏 Danksagungen

- **OpenAI Whisper** - Exzellente Speech-to-Text-Engine
- **Ollama** - Einfache lokale LLM-Deployment-Lösung
- **Qwen Team** - Leistungsstarkes mehrsprachiges LLM
- **Gradio** - Schnelle Prototyping-Lösung für ML-Interfaces
