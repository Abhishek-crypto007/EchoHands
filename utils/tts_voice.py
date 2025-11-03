from gtts import gTTS
import streamlit as st
import os
import tempfile

def speak_text(text):
    if not text.strip():
        st.warning("Please type something before converting to speech!")
        return

    tts = gTTS(text=text, lang='en')
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)

    st.audio(temp_file.name, format='audio/mp3')
