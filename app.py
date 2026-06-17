import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from langdetect import detect, LangDetectException
import tempfile
import os
import io
import json
import time
import threading
import queue
import wave
import struct
from datetime import datetime
from pathlib import Path
import base64

st.set_page_config(
    page_title="VoiceTranslate",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
  }
  .stApp {
    background: linear-gradient(135deg, #0d0f1a 0%, #111827 50%, #0a0d1a 100%);
    min-height: 100vh;
  }
  [data-testid="stSidebar"] {
    background: rgba(255,255,255,0.03);
    border-right: 1px solid rgba(255,255,255,0.07);
  }
  [data-testid="stSidebar"] .stSelectbox label,
  [data-testid="stSidebar"] .stRadio label,
  [data-testid="stSidebar"] p,
  [data-testid="stSidebar"] span {
    color: rgba(255,255,255,0.75) !important;
  }
  .app-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    margin-bottom: 0.5rem;
  }
  .app-title {
    font-size: 2.8rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #a78bfa 0%, #60a5fa 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
    margin: 0;
  }
  .app-subtitle {
    color: rgba(255,255,255,0.45);
    font-size: 1rem;
    font-weight: 400;
    letter-spacing: 0.05em;
    margin-top: 0.5rem;
    text-transform: uppercase;
  }
  .glass-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    backdrop-filter: blur(12px);
    margin-bottom: 1rem;
  }
  .card-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.35);
    margin-bottom: 0.6rem;
  }
  .card-content {
    font-size: 1rem;
    color: rgba(255,255,255,0.88);
    line-height: 1.7;
    font-family: 'Inter', sans-serif;
  }
  .card-content.mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.92rem;
  }
  .status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.4rem 0.9rem;
    border-radius: 100px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.04em;
  }
  .status-idle {
    background: rgba(255,255,255,0.06);
    color: rgba(255,255,255,0.45);
    border: 1px solid rgba(255,255,255,0.1);
  }
  .status-recording {
    background: rgba(239,68,68,0.15);
    color: #f87171;
    border: 1px solid rgba(239,68,68,0.3);
  }
  .status-processing {
    background: rgba(251,191,36,0.12);
    color: #fbbf24;
    border: 1px solid rgba(251,191,36,0.25);
  }
  .status-done {
    background: rgba(52,211,153,0.12);
    color: #34d399;
    border: 1px solid rgba(52,211,153,0.25);
  }
  @keyframes pulse-ring {
    0%   { transform: scale(0.85); opacity: 0.8; }
    50%  { transform: scale(1.15); opacity: 0.3; }
    100% { transform: scale(0.85); opacity: 0.8; }
  }
  .pulse-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #f87171;
    animation: pulse-ring 1.2s ease-in-out infinite;
    display: inline-block;
  }
  .history-item {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.7rem;
    transition: border-color 0.2s;
  }
  .history-item:hover {
    border-color: rgba(167,139,250,0.3);
  }
  .history-meta {
    font-size: 0.7rem;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.4rem;
    font-family: 'JetBrains Mono', monospace;
  }
  .history-orig { color: rgba(255,255,255,0.6); font-size: 0.88rem; margin-bottom: 0.3rem; }
  .history-trans { color: #a78bfa; font-size: 0.88rem; font-weight: 500; }
  .stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s !important;
    border: none !important;
    padding: 0.55rem 1.2rem !important;
  }
  div[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1.5px dashed rgba(255,255,255,0.12) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
  }
  div[data-testid="stFileUploader"]:hover {
    border-color: rgba(167,139,250,0.4) !important;
  }
  hr { border-color: rgba(255,255,255,0.07) !important; }
  .dl-btn {
    display: inline-block;
    padding: 0.5rem 1.1rem;
    background: rgba(52,211,153,0.12);
    color: #34d399 !important;
    border: 1px solid rgba(52,211,153,0.25);
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 600;
    text-decoration: none !important;
    letter-spacing: 0.03em;
    transition: background 0.2s;
  }
  .dl-btn:hover { background: rgba(52,211,153,0.22); }
  .stAlert { border-radius: 12px !important; }
  .block-container p, .block-container span, .block-container div {
    color: rgba(255,255,255,0.82);
  }
</style>
""", unsafe_allow_html=True)


LANGUAGE_OPTIONS = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Dutch": "nl",
    "Russian": "ru",
    "Chinese (Simplified)": "zh-CN",
    "Chinese (Traditional)": "zh-TW",
    "Japanese": "ja",
    "Korean": "ko",
    "Arabic": "ar",
    "Hindi": "hi",
    "Bengali": "bn",
    "Turkish": "tr",
    "Vietnamese": "vi",
    "Thai": "th",
    "Polish": "pl",
    "Swedish": "sv",
    "Norwegian": "no",
    "Danish": "da",
    "Finnish": "fi",
    "Greek": "el",
    "Hebrew": "iw",
    "Indonesian": "id",
    "Malay": "ms",
    "Romanian": "ro",
    "Ukrainian": "uk",
    "Czech": "cs",
    "Hungarian": "hu",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn",
    "Urdu": "ur",
    "Persian": "fa",
    "Swahili": "sw",
}

LANG_CODE_TO_NAME = {v: k for k, v in LANGUAGE_OPTIONS.items()}
LANG_CODE_TO_NAME.update({
    "zh-cn": "Chinese (Simplified)",
    "zh-tw": "Chinese (Traditional)",
    "zh": "Chinese",
})


def init_state():
    defaults = {
        "recording": False,
        "original_text": "",
        "translated_text": "",
        "detected_lang": "",
        "history": [],
        "status": "idle",
        "status_msg": "Ready",
        "audio_frames": [],
        "stop_flag": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


def detect_language(text: str) -> str:
    try:
        code = detect(text)
        return LANG_CODE_TO_NAME.get(code, code.upper())
    except LangDetectException:
        return "Unknown"


def translate_text(text: str, target_lang_code: str) -> str:
    if not text.strip():
        return ""
    translator = GoogleTranslator(source="auto", target=target_lang_code)
    return translator.translate(text)


def transcribe_audio_file(file_path: str) -> str:
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.pause_threshold = 0.8

    with sr.AudioFile(file_path) as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.record(source)

    return recognizer.recognize_google(audio, show_all=False)


def convert_to_wav(uploaded_file, suffix: str) -> str:
    tmp_input = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp_input.write(uploaded_file.read())
    tmp_input.flush()
    tmp_input.close()

    if suffix.lower() == ".wav":
        return tmp_input.name

    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_file(tmp_input.name)
        tmp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        audio.export(tmp_wav.name, format="wav")
        tmp_wav.close()
        os.unlink(tmp_input.name)
        return tmp_wav.name
    except Exception as e:
        os.unlink(tmp_input.name)
        raise RuntimeError(
            f"Could not convert audio file: {e}\n"
            "Make sure ffmpeg is installed (`sudo apt install ffmpeg` or `brew install ffmpeg`)."
        )


def record_microphone(duration: int = 10) -> sr.AudioData | None:
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000
    recognizer.pause_threshold = 1.5
    recognizer.dynamic_energy_threshold = True

    try:
        with sr.Microphone() as source:
            st.session_state.status = "recording"
            st.session_state.status_msg = "Listening… speak now"
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            audio = recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
        return audio
    except sr.WaitTimeoutError:
        raise RuntimeError("No speech detected within the timeout. Try again.")
    except OSError as e:
        raise RuntimeError(
            f"Microphone error: {e}\n"
            "Ensure a microphone is connected and browser/OS permissions are granted."
        )


def process_and_translate(
    audio: sr.AudioData | None = None,
    wav_path: str | None = None,
    target_lang: str = "en"
) -> tuple[str, str, str]:
    recognizer = sr.Recognizer()
    st.session_state.status = "processing"
    st.session_state.status_msg = "Transcribing…"

    try:
        if audio is not None:
            raw_text = recognizer.recognize_google(audio)
        elif wav_path:
            raw_text = transcribe_audio_file(wav_path)
        else:
            raise ValueError("No audio source provided.")
    except sr.UnknownValueError:
        raise RuntimeError("Speech not understood. Speak clearly and try again.")
    except sr.RequestError as e:
        raise RuntimeError(
            f"Google Speech API error: {e}\n"
            "Check your internet connection."
        )

    detected = detect_language(raw_text)

    st.session_state.status_msg = "Translating…"
    translated = translate_text(raw_text, target_lang)

    return raw_text, translated, detected


def make_download_link(text: str, filename: str = "translation.txt") -> str:
    b64 = base64.b64encode(text.encode()).decode()
    href = f'data:file/txt;base64,{b64}'
    return f'<a class="dl-btn" href="{href}" download="{filename}">⬇ Download translation</a>'


def status_badge_html(status: str, msg: str) -> str:
    icons = {
        "idle":       ("⬤", "status-idle"),
        "recording":  ('<span class="pulse-dot"></span>', "status-recording"),
        "processing": ("◌", "status-processing"),
        "done":       ("✓", "status-done"),
        "error":      ("✕", "status-idle"),
    }
    icon, cls = icons.get(status, ("⬤", "status-idle"))
    return f'<span class="status-badge {cls}">{icon}&nbsp; {msg}</span>'


def add_to_history(original: str, translated: str, detected: str, target: str):
    entry = {
        "ts": datetime.now().strftime("%H:%M:%S"),
        "original": original,
        "translated": translated,
        "detected": detected,
        "target": target,
    }
    st.session_state.history.insert(0, entry)
    if len(st.session_state.history) > 20:
        st.session_state.history.pop()


with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")

    input_mode = st.radio(
        "Input method",
        ["🎙️ Record from Microphone", "📁 Upload Audio File"],
        help="Choose how to provide audio for transcription."
    )

    st.markdown("---")

    target_lang_name = st.selectbox(
        "Translate to",
        list(LANGUAGE_OPTIONS.keys()),
        index=0,
        help="Select the language you want the speech translated into."
    )
    target_lang_code = LANGUAGE_OPTIONS[target_lang_name]

    st.markdown("---")

    if "Microphone" in input_mode:
        max_duration = st.slider(
            "Max recording duration (s)",
            min_value=5, max_value=60, value=15, step=5,
            help="Recording stops automatically after silence or this limit."
        )
    else:
        max_duration = 15

    st.markdown("---")
    st.markdown(
        '<p style="color:rgba(255,255,255,0.3);font-size:0.72rem;line-height:1.6;">'
        'Powered by Google Speech API · deep-translator · langdetect'
        '</p>',
        unsafe_allow_html=True
    )


st.markdown(
    '<div class="app-header">'
    '<p class="app-title">VoiceTranslate</p>'
    '<p class="app-subtitle">Speech Recognition &amp; Real-time Translation</p>'
    '</div>',
    unsafe_allow_html=True
)

status_placeholder = st.empty()
status_placeholder.markdown(
    status_badge_html(st.session_state.status, st.session_state.status_msg),
    unsafe_allow_html=True
)

st.markdown("---")

col_ctrl, col_result = st.columns([1, 1.6], gap="large")

with col_ctrl:
    if "Microphone" in input_mode:
        st.markdown("#### 🎙️ Microphone Recording")
        st.caption(
            "Click **Start Listening**, speak clearly, then wait for the "
            "recording to stop automatically after a pause."
        )

        btn_col1, btn_col2 = st.columns(2)
        start_btn = btn_col1.button(
            "▶ Start Listening",
            type="primary",
            disabled=st.session_state.recording,
            use_container_width=True
        )
        stop_btn = btn_col2.button(
            "■ Stop",
            type="secondary",
            disabled=not st.session_state.recording,
            use_container_width=True
        )

        if stop_btn:
            st.session_state.stop_flag = True
            st.session_state.recording = False
            st.session_state.status = "idle"
            st.session_state.status_msg = "Stopped"

        if start_btn and not st.session_state.recording:
            st.session_state.recording = True
            st.session_state.stop_flag = False
            st.session_state.original_text = ""
            st.session_state.translated_text = ""
            st.session_state.detected_lang = ""
            st.session_state.status = "recording"
            st.session_state.status_msg = "Initialising microphone…"
            status_placeholder.markdown(
                status_badge_html("recording", "Initialising microphone…"),
                unsafe_allow_html=True
            )

            with st.spinner("🎙️ Listening…"):
                try:
                    audio = record_microphone(duration=max_duration)
                    orig, trans, detected = process_and_translate(
                        audio=audio,
                        target_lang=target_lang_code
                    )
                    st.session_state.original_text = orig
                    st.session_state.translated_text = trans
                    st.session_state.detected_lang = detected
                    st.session_state.status = "done"
                    st.session_state.status_msg = f"Done · {detected} → {target_lang_name}"
                    add_to_history(orig, trans, detected, target_lang_name)
                except RuntimeError as e:
                    st.session_state.status = "error"
                    st.session_state.status_msg = "Error"
                    st.error(str(e))
                finally:
                    st.session_state.recording = False

            st.rerun()

    else:
        st.markdown("#### 📁 Upload Audio File")
        st.caption("Supported formats: WAV, MP3, M4A, FLAC (max 200 MB).")

        uploaded = st.file_uploader(
            "Drop your audio file here",
            type=["wav", "mp3", "m4a", "flac"],
            label_visibility="collapsed"
        )

        if uploaded:
            st.audio(uploaded, format=f"audio/{uploaded.name.split('.')[-1]}")

            if st.button("🔍 Transcribe & Translate", type="primary", use_container_width=True):
                suffix = Path(uploaded.name).suffix.lower()
                st.session_state.status = "processing"
                st.session_state.status_msg = "Processing file…"

                with st.spinner("Processing audio…"):
                    wav_path = None
                    try:
                        uploaded.seek(0)
                        wav_path = convert_to_wav(uploaded, suffix)
                        orig, trans, detected = process_and_translate(
                            wav_path=wav_path,
                            target_lang=target_lang_code
                        )
                        st.session_state.original_text = orig
                        st.session_state.translated_text = trans
                        st.session_state.detected_lang = detected
                        st.session_state.status = "done"
                        st.session_state.status_msg = f"Done · {detected} → {target_lang_name}"
                        add_to_history(orig, trans, detected, target_lang_name)
                    except RuntimeError as e:
                        st.session_state.status = "error"
                        st.session_state.status_msg = "Error"
                        st.error(str(e))
                    except Exception as e:
                        st.session_state.status = "error"
                        st.session_state.status_msg = "Error"
                        st.error(f"Unexpected error: {e}")
                    finally:
                        if wav_path and os.path.exists(wav_path):
                            os.unlink(wav_path)

                st.rerun()


with col_result:
    st.markdown("#### 📝 Results")

    if st.session_state.original_text:
        if st.session_state.detected_lang:
            st.markdown(
                f'<span class="status-badge status-done">🌐 Detected: '
                f'{st.session_state.detected_lang}</span>',
                unsafe_allow_html=True
            )
            st.markdown("")

        st.markdown(
            f'<div class="glass-card">'
            f'<div class="card-label">Original transcript</div>'
            f'<div class="card-content">{st.session_state.original_text}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="glass-card" style="border-color:rgba(167,139,250,0.2);">'
            f'<div class="card-label" style="color:#a78bfa;">Translation → {target_lang_name}</div>'
            f'<div class="card-content" style="color:#c4b5fd;">{st.session_state.translated_text}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        dl_content = (
            f"Original ({st.session_state.detected_lang}):\n"
            f"{st.session_state.original_text}\n\n"
            f"Translation ({target_lang_name}):\n"
            f"{st.session_state.translated_text}"
        )
        st.markdown(make_download_link(dl_content), unsafe_allow_html=True)

    else:
        st.markdown(
            '<div class="glass-card" style="text-align:center;padding:3rem 1.5rem;">'
            '<div style="font-size:2.5rem;margin-bottom:0.8rem;">🎤</div>'
            '<div style="color:rgba(255,255,255,0.4);font-size:0.92rem;">'
            'Transcription and translation will appear here.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

st.markdown("---")
hist_col, btn_col = st.columns([4, 1])
hist_col.markdown("#### 🕓 Translation History")

if btn_col.button("Clear history", type="secondary"):
    st.session_state.history = []
    st.rerun()

if st.session_state.history:
    for entry in st.session_state.history:
        st.markdown(
            f'<div class="history-item">'
            f'<div class="history-meta">{entry["ts"]} · '
            f'{entry["detected"]} → {entry["target"]}</div>'
            f'<div class="history-orig">"{entry["original"]}"</div>'
            f'<div class="history-trans">↳ "{entry["translated"]}"</div>'
            f'</div>',
            unsafe_allow_html=True
        )
else:
    st.markdown(
        '<p style="color:rgba(255,255,255,0.25);font-size:0.88rem;">'
        'No history yet. Transcribe some audio to get started.'
        '</p>',
        unsafe_allow_html=True
    )

status_placeholder.markdown(
    status_badge_html(st.session_state.status, st.session_state.status_msg),
    unsafe_allow_html=True
)
