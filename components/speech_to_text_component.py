# import streamlit.components.v1 as components
# import os

# def speech_to_text():
#     js_path = os.path.join(os.path.dirname(__file__), "web_speech.js")
#     with open(js_path, "r") as f:
#         js_code = f.read()

#     html_code = f"""
#     <div style="text-align:center;">
#         <button id="start-btn" style="padding:10px 20px;margin:10px;">🎙️ Start Speaking</button>
#         <button id="stop-btn" style="padding:10px 20px;margin:10px;">🛑 Stop</button>
#         <p id="output" style="margin-top:20px;font-size:18px;color:#333;">Click start to speak...</p>
#         <script>{js_code}</script>
#     </div>
#     """
#     return components.html(html_code, height=300)
import streamlit as st
import streamlit.components.v1 as components

def speech_to_text():
    st.markdown("🎙️ Click and speak — your words will appear live below:")

    # HTML + JS for Web Speech API
    component_html = """
    <script>
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;

    let finalTranscript = '';

    function startRecognition() {
        recognition.start();
        const output = document.getElementById('stt_output');
        output.innerText = 'Listening... 🎤';

        recognition.onresult = (event) => {
            let interimTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript + ' ';
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }
            output.innerText = finalTranscript + interimTranscript;
            window.parent.postMessage({type: 'stt_text', text: finalTranscript}, '*');
        };
    }
    </script>

    <button onclick="startRecognition()">🎤 Start Speech</button>
    <p id="stt_output" style="font-size:18px;color:#2b7cff;margin-top:10px;">Ready</p>
    """

    components.html(component_html, height=200)
    spoken_text = st.session_state.get("spoken_text", "")
    return spoken_text

