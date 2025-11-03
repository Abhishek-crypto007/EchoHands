# app.py
import streamlit as st
import cv2
import threading
import time
import numpy as np
import os
from utils.gesture_recognition import analyze_frame
from utils.emotion_detection import detect_emotion_from_frame
from utils.tts_utils import text_to_mp3_bytes, clean_tmp
from PIL import Image
import tempfile
import base64
import streamlit.components.v1 as components
import urllib.parse

from components.speech_to_text_component import speech_to_text
from utils.sign_language import display_sign_for_text
from utils.emotion_detection import show_emotion_from_text
from utils.tts_voice import speak_text




# ---- SAFE SESSION STATE INITIALIZATION ----
default_session_values = {
    "running": False,
    "spoken_text": "",
    "cap": None,
    "frame": None,
    "sos_log": [],
    "tmp_audio": None,
    "last_transcript": "",
    "last_spoke": 0.0,
}
for key, val in default_session_values.items():
    if key not in st.session_state:
        st.session_state[key] = val
# -------------------------------------------

st.set_page_config(
    page_title="EcoHands - Inclusive Communication",
    page_icon="🖐️",
    layout="centered"
)
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { padding-left: 1rem; padding-right: 1rem; }
    [data-testid="column"] { padding: 0.5rem !important; }
</style>
""", unsafe_allow_html=True)

# if "running" not in st.session_state:
#     st.session_state.running = False
# if "spoken_text" not in st.session_state:
#     st.session_state.spoken_text = ""

# st.set_page_config(page_title="EcoHands - Inclusive Communication", page_icon="🖐️", layout="centered")

# st.title("🖐️ EcoHands | Inclusive Communication Demo")
# st.markdown("Bridging communication between **hearing** and **hearing-impaired** communities!")

# st.divider()

# st.markdown("""
# <script>
# window.addEventListener("message", (event) => {
#     if (event.data.type === "stt_text") {
#         const text = event.data.text;
#         window.parent.postMessage({ type: "streamlit:setComponentValue", value: text }, "*");
#     }
# });
# </script>
# """, unsafe_allow_html=True)
# # =======================
# # SECTION 1: Hearing Person
# # =======================
# st.header("👂 Hearing Person (Speech → Sign + Emotion)")
# spoken_text = speech_to_text()

# # if spoken_text:
# #     st.success(f"You said: {spoken_text}")
# #     show_emotion_from_text(spoken_text)
# #     display_sign_for_text(spoken_text)
# if isinstance(spoken_text, str) and spoken_text.strip():
#     st.success(f"You said: {spoken_text}")
#     show_emotion_from_text(spoken_text)
#     display_sign_for_text(spoken_text)


# st.divider()

# # =======================
# # SECTION 2: Deaf Person
# # =======================
# st.header("🫱 Deaf Person (Text → Voice)")

# typed_reply = st.text_area("✍️ Type your message to be spoken aloud:", "")
# if st.button("🔊 Speak This Text"):
#     speak_text(typed_reply)


# # st.set_page_config(page_title="Ecohands — Hackathon Demo", layout="wide")

# # --- Session state keys
# if "cap" not in st.session_state:
#     st.session_state.cap = None
# if "running" not in st.session_state:
#     st.session_state.running = False
# if "frame" not in st.session_state:
#     st.session_state.frame = None
# if "sos_log" not in st.session_state:
#     st.session_state.sos_log = []
# if "tmp_audio" not in st.session_state:
#     st.session_state.tmp_audio = None

# # If a transcript was sent via query param, store in session_state once
# query_params = st.experimental_get_query_params()
# if "transcript" in query_params:
#     # query_params values are lists
#     t = query_params.get("transcript", [""])[0]
#     # decode
#     t = urllib.parse.unquote_plus(t)
#     st.session_state["last_transcript"] = t
# else:
#     # ensure key exists
#     if "last_transcript" not in st.session_state:
#         st.session_state["last_transcript"] = ""

# --- UI layout
st.title("Ecohands — Emotion + Gesture Demo (Phase 1)")
st.markdown("**Live demo:** webcam → gesture + emotion → tone-aware speech. Two-way demo: typed text → voiced speech + simulated sign animation. Use the **Voice Input** box to speak (browser mic STT).")

col1, col2 = st.columns([2, 1])

with col1:
    video_placeholder = st.empty()
    overlay_info = st.empty()
with col2:
    st.header("Controls")
    start_btn = st.button("Start Camera")
    stop_btn = st.button("Stop Camera")
    st.write("")
    st.write("Send text (hearing → deaf):")
    text_input = st.text_input("Type a message to convert to speech and simulated sign", "")
    lang = st.selectbox("TTS language", options=["en", "hi", "ta"], index=0)
    play_btn = st.button("Play TTS & Show Sign")
    st.markdown("---")
    st.subheader("Voice Input (Browser STT)")
    st.markdown(
        """
        Use the **Start Listening** button in the widget below to transcribe speech using your browser's Web Speech API.
        When finished, press **Send To App** to send the transcript into Streamlit (the page reloads with the transcript).
        """
    )
    # We'll embed a small HTML/JS component for Web Speech API
    st.markdown("**Select STT language for browser:**")
    stt_lang = st.selectbox("STT language (browser)", options=[
        ("English - en-US","en-US"),
        ("Hindi - hi-IN","hi-IN"),
        ("Tamil - ta-IN","ta-IN")
    ], format_func=lambda x: x[0], index=0)
    # Use the value (language code)
    stt_lang_code = stt_lang[1]

    # Put the component below
    st.markdown("**Voice Input Widget**")
    speech_widget_html = f"""
    <!doctype html>
    <html>
      <head>
        <meta charset="utf-8" />
        <style>
          body {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial; margin: 0; padding: 8px; }}
          .box {{ border: 1px solid #ddd; border-radius: 8px; padding: 10px; background: #fff; }}
          .transcript {{ min-height: 60px; border: 1px dashed #ccc; padding: 8px; margin-top: 8px; }}
          button {{ margin-right: 6px; padding: 8px 10px; }}
          .interim {{ color: #777; }}
        </style>
      </head>
      <body>
        <div class="box">
          <div>
            <button id="startBtn">Start Listening</button>
            <button id="stopBtn" disabled>Stop</button>
            <button id="sendBtn" disabled>Send To App</button>
            <select id="langSel" style="margin-left:8px;">
              <option value="en-US">English (en-US)</option>
              <option value="hi-IN">Hindi (hi-IN)</option>
              <option value="ta-IN">Tamil (ta-IN)</option>
            </select>
          </div>
          <div style="margin-top:8px;">
            <div><strong>Live transcript</strong> (interim underlined):</div>
            <div id="transcript" class="transcript"></div>
          </div>
        </div>

        <script>
          const startBtn = document.getElementById('startBtn');
          const stopBtn = document.getElementById('stopBtn');
          const sendBtn = document.getElementById('sendBtn');
          const transcriptEl = document.getElementById('transcript');
          const langSel = document.getElementById('langSel');

          // initialize selected language from Python
          langSel.value = "{stt_lang_code}";

          let recognition = null;
          let finalTranscript = '';

          function setupRecognition() {{
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
              transcriptEl.innerHTML = '<span style="color:red">Web Speech API not supported in this browser. Please use Chrome or Edge.</span>';
              startBtn.disabled = true;
              return null;
            }}
            const rec = new SpeechRecognition();
            rec.interimResults = true;
            rec.maxAlternatives = 1;
            rec.continuous = true;
            rec.lang = langSel.value || "{stt_lang_code}";

            rec.onresult = (event) => {{
              let interim = '';
              for (let i = event.resultIndex; i < event.results.length; ++i) {{
                const res = event.results[i];
                if (res.isFinal) {{
                  finalTranscript += res[0].transcript + ' ';
                }} else {{
                  interim += res[0].transcript;
                }}
              }}
              // show final + interim (interim in gray)
              transcriptEl.innerHTML = '<span>' + finalTranscript + '</span>' + (interim ? ('<span class="interim"><u>' + interim + '</u></span>') : '');
              // enable send if any text
              sendBtn.disabled = (finalTranscript.trim().length === 0 && interim.trim().length === 0);
            }};

            rec.onerror = (e) => {{
              console.error('Speech recognition error', e);
            }};

            rec.onend = () => {{
              // when ends, allow start again
              startBtn.disabled = false;
              stopBtn.disabled = true;
            }};

            return rec;
          }}

          startBtn.addEventListener('click', () => {{
            if (!recognition) recognition = setupRecognition();
            try {{
              recognition.lang = langSel.value || "{stt_lang_code}";
              recognition.start();
              startBtn.disabled = true;
              stopBtn.disabled = false;
              sendBtn.disabled = true;
            }} catch (e) {{
              console.error(e);
            }}
          }});

          stopBtn.addEventListener('click', () => {{
            if (recognition) {{
              recognition.stop();
              startBtn.disabled = false;
              stopBtn.disabled = true;
              // enable send if we have transcript
              sendBtn.disabled = (finalTranscript.trim().length === 0);
            }}
          }});

          sendBtn.addEventListener('click', () => {{
            // assemble text to send
            const textToSend = finalTranscript.trim();
            if (!textToSend) return;
            // encode and navigate top-level to include transcript param
            const encoded = encodeURIComponent(textToSend);
            const base = window.top.location.pathname;
            // Keep existing other query params? For simplicity, replace
            window.top.location.href = base + '?transcript=' + encoded;
          }});

          // update lang when changed by Python UI? (no two-way comm here)
        </script>
      </body>
    </html>
    """

    # embed component; height is generous
    components.html(speech_widget_html, height=260, scrolling=True)

    st.markdown("---")
    st.subheader("Status")
    gesture_text = st.empty()
    emotion_text = st.empty()
    sos_warning = st.empty()
    st.markdown("---")
    st.subheader("SOS Log (latest)")
    sos_log_box = st.empty()

# --- Helper functions
def camera_worker():
    """Background camera capture loop"""
    cap = st.session_state.cap
    while st.session_state.running:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.05)
            continue
        # store latest frame
        st.session_state.frame = frame
        time.sleep(0.05)
    # cleanup on stop
    try:
        cap.release()
    except Exception:
        pass
    st.session_state.cap = None

def start_camera():
    if st.session_state.cap is None:
        cap = cv2.VideoCapture(0)
        # try set resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        st.session_state.cap = cap
    st.session_state.running = True
    t = threading.Thread(target=camera_worker, daemon=True)
    t.start()

def stop_camera():
    st.session_state.running = False
    st.session_state.frame = None
    # cleanup temp audio
    if st.session_state.tmp_audio:
        clean_tmp(st.session_state.tmp_audio)
        st.session_state.tmp_audio = None

# --- Button actions
if start_btn:
    start_camera()
if stop_btn:
    stop_camera()

# If a transcript came in via query params, show it as the "received speech"
received_transcript = st.session_state.get("last_transcript", "")
if received_transcript:
    st.markdown("### Received transcript (from browser STT)")
    st.info(received_transcript)
    # show sign mapping & TTS generation for the received transcript
    # map to sign GIF
    msg_lower = received_transcript.lower()
    sign_path = None
    if "hello" in msg_lower or "hi" in msg_lower:
        sign_path = "assets/sign_hello.gif"
    elif "help" in msg_lower or "save" in msg_lower or "emergency" in msg_lower:
        sign_path = "assets/sign_help.gif"
    else:
        sign_path = "assets/sign_hello.gif"
    st.markdown("**Simulated sign / TTS for received speech**")
    mp3_path = text_to_mp3_bytes(received_transcript, lang=lang)
    st.session_state.tmp_audio = mp3_path
    if mp3_path and os.path.exists(mp3_path):
        audio_bytes = open(mp3_path, "rb").read()
        st.audio(audio_bytes, format="audio/mp3")
    if os.path.exists(sign_path):
        with open(sign_path, "rb") as f:
            st.image(f.read(), caption="Simulated sign (animated)", use_column_width=True)
    else:
        st.info("Sign GIF not found. Put sign_hello.gif and sign_help.gif into /assets/")
    # Provide a "Clear transcript" link (will reload without 'transcript')
    if st.button("Clear received transcript"):
        # reload without query params by redirecting using JS
        st.experimental_set_query_params()
        st.session_state["last_transcript"] = ""

# --- Play typed text as TTS + show simulated sign
if play_btn and text_input.strip():
    # choose sign mapping for demonstration
    msg_lower = text_input.strip().lower()
    sign_path = None
    if "hello" in msg_lower or "hi" in msg_lower:
        sign_path = "assets/sign_hello.gif"
    elif "help" in msg_lower or "save" in msg_lower or "emergency" in msg_lower:
        sign_path = "assets/sign_help.gif"
    else:
        # default to hello GIF for unknown messages
        sign_path = "assets/sign_hello.gif"

    # generate TTS file
    mp3_path = text_to_mp3_bytes(text_input, lang=lang)
    st.session_state.tmp_audio = mp3_path

    if mp3_path and os.path.exists(mp3_path):
        # display audio player
        audio_bytes = open(mp3_path, "rb").read()
        st.audio(audio_bytes, format="audio/mp3")
    else:
        st.warning("TTS generation failed.")

    # show sign GIF
    if os.path.exists(sign_path):
        with open(sign_path, "rb") as f:
            st.image(f.read(), caption="Simulated sign (animated)", use_column_width=True)
    else:
        st.info("Sign GIF not found. Put sign_hello.gif and sign_help.gif into /assets/")

# --- Main render loop (update UI from latest frame)
def render_loop():
    if st.session_state.frame is None:
        video_placeholder.image(np.zeros((480, 640, 3), dtype=np.uint8), channels="BGR")
        gesture_text.markdown("Gesture: —")
        emotion_text.markdown("Emotion: —")
        sos_warning.markdown("")
        sos_log_box.json(st.session_state.sos_log[-6:])
        return

    frame = st.session_state.frame.copy()

    # analyze
    try:
        result = analyze_frame(frame)
        gesture = result.get("gesture", "none")
    except Exception as e:
        gesture = "none"

    try:
        emotion = detect_emotion_from_frame(frame)
    except Exception:
        emotion = "neutral"

    # Draw small overlays on frame (text)
    display = frame.copy()
    cv2.putText(display, f"Gesture: {gesture}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
    cv2.putText(display, f"Emotion: {emotion}", (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)

    # If SOS, display red banner
    sos_flag = False
    if gesture == "help" or emotion in ["angry", "fear", "disgust"]:
        sos_flag = True
        cv2.rectangle(display, (0,0), (display.shape[1], 40), (0,0,255), -1)
        cv2.putText(display, "SOS DETECTED", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)

    # show in UI
    video_placeholder.image(display, channels="BGR")

    # update side texts
    gesture_text.markdown(f"**Gesture:** {gesture}")
    emotion_text.markdown(f"**Emotion:** {emotion}")

    if sos_flag:
        sos_warning.markdown("⚠️ **SOS detected!** (prototype) — check SOS log below.")
        st.session_state.sos_log.append({
            "time": time.time(),
            "gesture": gesture,
            "emotion": emotion
        })
    else:
        sos_warning.markdown("")

    # show latest sos entries
    sos_log_box.json(st.session_state.sos_log[-6:])

    # Auto-speak for simple gestures (hello/help)
    # NOTE: throttle speaking to avoid repeated outputs: use a tiny lock via session_state
    last_spoke = st.session_state.get("last_spoke", 0)
    now = time.time()
    if now - last_spoke > 2.2:  # speak at most once every 2.2s
        if gesture == "hello":
            # simple voice text for hello, tone based on emotion
            text = "Hello!"
            # generate TTS and play inline
            mp3 = text_to_mp3_bytes(text, lang="en")
            st.session_state.tmp_audio = mp3
            if mp3 and os.path.exists(mp3):
                audio_bytes = open(mp3, "rb").read()
                st.audio(audio_bytes, format="audio/mp3")
        elif gesture == "help":
            text = "Help! Please help me!"
            mp3 = text_to_mp3_bytes(text, lang="en")
            st.session_state.tmp_audio = mp3
            if mp3 and os.path.exists(mp3):
                audio_bytes = open(mp3, "rb").read()
                st.audio(audio_bytes, format="audio/mp3")
        st.session_state.last_spoke = now

# Loop: run render_loop many times while camera running
while True:
    if not st.session_state.running:
        # not running; small sleep then continue
        render_loop()
        time.sleep(0.2)
        # Break out of continuous loop only when Streamlit reruns triggers (Streamlit will re-execute file)
        break
    # when running, keep updating quickly
    render_loop()
    time.sleep(0.12)

#Speech to text component
from components.speech_to_text_component import speech_to_text

st.subheader("🎤 Live Speech to Text")
spoken_text = speech_to_text()

# You can display or route it to sign/emotion logic
if spoken_text:
    st.success(f"You said: {spoken_text}")
