# utils/gesture_recognition.py
import numpy as np
import mediapipe as mp
import cv2

mp_hands = mp.solutions.hands
mp_face = mp.solutions.face_mesh

# Use MediaPipe Hands & Face Mesh
hands_detector = mp_hands.Hands(static_image_mode=False,
                                max_num_hands=2,
                                min_detection_confidence=0.5,
                                min_tracking_confidence=0.5)
face_detector = mp_face.FaceMesh(static_image_mode=False,
                                 max_num_faces=1,
                                 min_detection_confidence=0.5,
                                 min_tracking_confidence=0.5)

def _landmarks_to_pts(landmark_list, w, h):
    pts = []
    for lm in landmark_list:
        pts.append((int(lm.x * w), int(lm.y * h)))
    return pts

def hand_open_score(pts):
    # pts: list of 21 (x,y) Mediapipe hand landmarks scaled to image coordinates
    try:
        wrist = np.array(pts[0], dtype=float)
        tip_idxs = [8, 12, 16, 20]
        dists = []
        for i in tip_idxs:
            dists.append(np.linalg.norm(np.array(pts[i]) - wrist))
        hand_size = max(1.0, np.linalg.norm(np.array(pts[9]) - wrist))
        return float(np.mean(dists) / hand_size)
    except Exception:
        return 0.0

def analyze_frame(frame_bgr):
    """
    Input: BGR image (OpenCV)
    Output: dict { gesture: "hello"/"help"/"none", left_score, right_score, face_center_y (or None) }
    """
    h, w = frame_bgr.shape[:2]
    image_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

    hands_res = hands_detector.process(image_rgb)
    face_res = face_detector.process(image_rgb)

    left_pts = None
    right_pts = None
    left_score = 0.0
    right_score = 0.0

    if hands_res.multi_hand_landmarks and hands_res.multi_handedness:
        # map hands by handedness label
        for hand_landmarks, handedness in zip(hands_res.multi_hand_landmarks, hands_res.multi_handedness):
            label = handedness.classification[0].label.lower()  # 'left' or 'right'
            pts = _landmarks_to_pts(hand_landmarks.landmark, w, h)
            if label == "left":
                left_pts = pts
                left_score = hand_open_score(pts)
            else:
                right_pts = pts
                right_score = hand_open_score(pts)

    face_center_y = None
    if face_res.multi_face_landmarks:
        # compute approximate center y of face
        pts = _landmarks_to_pts(face_res.multi_face_landmarks[0].landmark, w, h)
        ys = [p[1] for p in pts]
        if ys:
            face_center_y = float(np.mean(ys))

    # heuristics
    left_open = left_score > 1.05
    right_open = right_score > 1.05

    # compute average hand y positions
    def avg_y(pts):
        return float(np.mean([p[1] for p in pts])) if pts else h + 1.0

    left_y = avg_y(left_pts) if left_pts else h + 1.0
    right_y = avg_y(right_pts) if right_pts else h + 1.0

    hands_above_face = False
    if face_center_y is not None:
        if (left_pts and right_pts and left_y < face_center_y and right_y < face_center_y):
            hands_above_face = True
        # also if both open and at least one above face
        if left_open and right_open and (left_y < face_center_y or right_y < face_center_y):
            hands_above_face = True

    gesture = "none"
    if left_open and right_open and hands_above_face:
        gesture = "help"
    elif left_open or right_open:
        gesture = "hello"

    return {
        "gesture": gesture,
        "left_score": left_score,
        "right_score": right_score,
        "face_center_y": face_center_y
    }
