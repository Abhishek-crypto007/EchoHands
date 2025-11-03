# Ecohands-demo (Phase 1) — Quickstart

## Goal
Live demo prototype for hackathon: gesture + emotion → voice, plus a two-way demo (typed speech → audio + sign GIF).

## Run locally
1. Create & activate virtualenv:
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate

2. Install dependencies:
   pip install -r requirements.txt

3. Run the app:
   streamlit run app.py

4. Open the URL printed by Streamlit (usually http://localhost:8501), allow camera.

## Notes
- This demo uses heuristics for gestures (open palm detection). It is not a full ASL recognizer.
- For the hearing→deaf animated sign: GIF placeholders are used (assets/sign_hello.gif, sign_help.gif). Replace with better avatar animations later.
- SOS events are logged in-memory. Replace with Firebase / FCM for production.
