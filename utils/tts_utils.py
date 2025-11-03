# utils/tts_utils.py
from gtts import gTTS
import tempfile
import os
from pathlib import Path

def text_to_mp3_bytes(text, lang="en"):
    """
    Generate an mp3 file in a temp file and return its path.
    Caller should serve the file or provide an <audio> tag pointing to it.
    """
    if not text:
        return None
    tts = gTTS(text=text, lang=lang)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp_name = tmp.name
    tmp.close()
    tts.save(tmp_name)
    return tmp_name

def clean_tmp(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass
