# SpeechTranslator
div align="center">

# 🎙️ VoiceTranslate

### Real-time Speech Recognition & Translation

*Capture voice or upload audio — transcribe, detect, and translate into 36 languages instantly.*

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)

</div>

---

## Overview

VoiceTranslate is a modern web application built with **Streamlit** that converts spoken language into written text and translates it in real time. It supports both live microphone input and uploaded audio files, automatically detects the spoken language, and delivers translations across 36 languages — all through a clean, dark-themed interface with no API key required.

---

## Features

- 🎙️ **Live microphone recording** with automatic silence detection
- 📁 **Audio file upload** — WAV, MP3, M4A, FLAC
- 🌐 **Automatic language detection** via `langdetect`
- 🔄 **36-language translation** powered by `deep-translator` (Google Translate)
- 🕓 **Translation history** — last 20 sessions stored per run
- ⬇️ **Download translations** as `.txt` files
- 🔴 **Animated status indicator** — idle, recording, processing, done
- ⚠️ **Graceful error handling** for mic issues, bad files, and network failures

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Streamlit |
| Speech-to-Text | SpeechRecognition (Google Web Speech API) |
| Translation | deep-translator (GoogleTranslator) |
| Language Detection | langdetect |
| Audio Conversion | pydub + ffmpeg |
| Microphone Input | PyAudio + PortAudio |

---

## Prerequisites

### Python
Version **3.9 or higher** is required.

### System Dependencies

These must be installed at the OS level before running the app.

**ffmpeg** — required for MP3, M4A, and FLAC conversion

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
# Extract and add the bin/ folder to your system PATH
```

**PortAudio** — required for microphone input

```bash
# macOS
brew install portaudio

# Ubuntu / Debian
sudo apt install portaudio19-dev

# Windows
# Typically bundled with the PyAudio pip wheel — no separate install needed
```

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/voicetranslate.git
cd voicetranslate

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate          # macOS / Linux
venv\Scripts\activate.bat         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the application
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

---

## Usage

### Microphone Recording

1. Select **🎙️ Record from Microphone** in the sidebar
2. Choose a **target language** from the dropdown
3. Adjust the **max recording duration** if needed (default: 15s)
4. Click **▶ Start Listening** and speak clearly
5. The app stops recording automatically after detecting silence
6. Transcription and translation appear instantly in the results panel

### Audio File Upload

1. Select **📁 Upload Audio File** in the sidebar
2. Choose a **target language** from the dropdown
3. Drag and drop or browse to a WAV / MP3 / M4A / FLAC file
4. Preview the audio using the built-in player
5. Click **🔍 Transcribe & Translate**
6. Results appear alongside a download button

---

## Supported Languages

Arabic · Bengali · Chinese (Simplified) · Chinese (Traditional) · Czech · Danish · Dutch · English · Finnish · French · German · Greek · Hebrew · Hindi · Hungarian · Indonesian · Italian · Japanese · Kannada · Korean · Malay · Norwegian · Persian · Polish · Portuguese · Romanian · Russian · Spanish · Swahili · Swedish · Tamil · Telugu · Thai · Turkish · Ukrainian · Urdu · Vietnamese

---

## Project Structure

```
voicetranslate/
├── app.py            # Main application
├── requirements.txt  # Python dependencies
└── README.md         # Documentation
```

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `PyAudio` fails to install | PortAudio not found | Install PortAudio first, then retry `pip install pyaudio` |
| MP3 / M4A / FLAC upload fails | ffmpeg not installed or not on PATH | Install ffmpeg and verify with `ffmpeg -version` |
| "Microphone error" at runtime | Permission denied or no device found | Grant microphone access in OS / browser settings |
| "Speech not understood" | Low audio quality or heavy background noise | Speak closer to the mic in a quieter environment |
| "Google Speech API error" | No internet connection | Ensure you have an active network connection |
| Blank translation returned | Source and target language are the same | Select a different target language |

---

## How It Works

```
Audio Input (mic or file)
        │
        ▼
SpeechRecognition → Google Web Speech API → Raw transcript
        │
        ├──► langdetect → Detected language label
        │
        ▼
deep-translator (GoogleTranslator, auto → target) → Translated text
        │
        ▼
Streamlit UI → History log → .txt download
```

> **No API key required.** The app uses Google's free Web Speech API endpoint via `SpeechRecognition` and Google Translate's public tier via `deep-translator`. An active internet connection is the only requirement.

---

## License

This project is licensed under the **MIT License** — free to use, modify, and distribute.

---

<div align="center">
  <sub>Built with Streamlit · SpeechRecognition · deep-translator · langdetect</sub>
</div>
