import streamlit as st
import time

def display_sign_for_text(text):
    # Mock sign generator for demo (replace with ML or video mapping)
    st.markdown("#### 🖐️ Sign Language Representation:")
    with st.spinner("Translating to signs..."):
        time.sleep(1)
    words = text.split()
    for word in words[:10]:  # Limit for demo
        st.write(f"👉 {word}")
        time.sleep(0.3)
