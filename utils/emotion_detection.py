from fer import FER
import cv2

# Initialize the FER emotion detector
emotion_detector = FER(mtcnn=True)

def detect_emotion_from_frame(frame):
    """
    Detects the dominant emotion from a given image frame using FER.
    Returns the emotion label as a string (e.g. 'happy', 'sad', 'neutral', etc.)
    """
    try:
        # Convert frame from BGR (OpenCV) to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        emotions = emotion_detector.detect_emotions(rgb_frame)
        if emotions:
            # Get the emotion dictionary for the first detected face
            emotion_data = emotions[0]["emotions"]
            # Return the highest-probability emotion
            dominant_emotion = max(emotion_data, key=emotion_data.get)
            return dominant_emotion
        else:
            return "neutral"
    except Exception as e:
        print("Emotion detection error:", e)
        return "neutral"

#speech_to_text_component.py
import streamlit as st
import text2emotion as te

def show_emotion_from_text(text):
    emotions = te.get_emotion(text)
    if not emotions:
        st.info("No clear emotion detected.")
        return
    main_emotion = max(emotions, key=emotions.get)
    emoji_map = {
        "Happy": "😄",
        "Angry": "😠",
        "Surprise": "😮",
        "Sad": "😢",
        "Fear": "😨"
    }
    st.markdown(f"#### Detected Emotion: {emoji_map.get(main_emotion, '🙂')} **{main_emotion}**")
