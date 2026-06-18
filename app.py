import cv2
import os
import streamlit as st
import numpy as np

from engines.face_mesh import process_face_mesh
from engines.face_recognition import get_face_embedding, cosine_similarity
from engines.object_detection import detect_objects
from engines.risk_engine import calculate_risk_score, get_risk_level
# Streamlit layout configuration
st.set_page_config(
    page_title="AI Proctoring MVP",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    .main { background-color: #0d0f12; color: #e2e8f0; }
    h1, h2, h3 { color: #f8fafc !important; font-family: 'Outfit', sans-serif; }
    .stMetric { background-color: #1a1f26; border-radius: 10px; padding: 15px; border: 1px solid #2d3748; }
    .stButton>button { width: 100%; border-radius: 8px; background-color: #3b82f6; color: white; font-weight: bold; }
    .stButton>button:hover { background-color: #2563eb; }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ AI Proctoring MVP")

# Sidebar for capturing reference face
st.sidebar.header("📸 Reference Capture")
st.sidebar.info("Capture a reference face profile at the start to enable real-time identity verification.")

# Setup Session State
if "ref_embedding" not in st.session_state:
    st.session_state.ref_embedding = None

capture_placeholder = st.sidebar.empty()
capture_button = capture_placeholder.button("Capture Reference Face")

# Display reference face status
if st.session_state.ref_embedding is None:
    st.sidebar.warning("⚠️ Reference face not captured. Identity verification disabled.")
else:
    st.sidebar.success("✅ Reference face captured successfully.")
    if st.sidebar.button("Reset Reference Face"):
        st.session_state.ref_embedding = None
        st.rerun()

# 10 Metric Placeholders created ONCE outside loop
cols1 = st.columns(5)
m_faces = cols1[0].empty()
m_eye = cols1[1].empty()
m_head = cols1[2].empty()
m_blink = cols1[3].empty()
m_liveness = cols1[4].empty()

cols2 = st.columns(5)
m_verify = cols2[0].empty()
m_phone = cols2[1].empty()
m_book = cols2[2].empty()
m_person = cols2[3].empty()
m_risk = cols2[4].empty()

st.subheader("📷 Live Stream Feed")
video_placeholder = st.empty()
run_feed = st.checkbox("Enable Proctoring Camera", value=True)

# Loop configurations and state caches
frame_count = 0

# Caches
cached_yolo_detections = []
cached_verification_status = "Not Verification"
cached_liveness = {"ear": 0.0, "blink_count": 0, "live": False}

if run_feed:
    cap = cv2.VideoCapture(0)
    # Optimization: Set webcam resolution to 640x480 for maximum FPS
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    while cap.isOpened() and run_feed:
        success, frame = cap.read()
        if not success:
            st.error("Webcam device not detected.")
            break

        frame_count += 1

        # --- PROCESS 1: MediaPipe (Runs EVERY Frame) ---
        frame, face_count, eye_direction, head_direction, liveness = process_face_mesh(frame)

        # --- PROCESS 2: YOLOv8n (Runs EVERY 10th Frame) ---
        if frame_count % 10 == 0 or frame_count == 1:
            cached_yolo_detections = detect_objects(frame)

        # Draw YOLO bounding boxes and count classes
        phone_detected = "No"
        book_detected = "No"
        person_count = 0

        for det in cached_yolo_detections:
            cls_name = det['class_name']
            conf = det['confidence']
            x1, y1, x2, y2 = det['box']

            if cls_name == "person":
                person_count += 1
            elif cls_name == "cell phone":
                phone_detected = "Yes"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(frame, f"PHONE {conf}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            elif cls_name == "book":
                book_detected = "Yes"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 165, 0), 2)
                cv2.putText(frame, f"BOOK {conf}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 2)
        # --- RISK ENGINE: Convert detections into active violations ---
        active_violations = []

        if phone_detected == "Yes":
            active_violations.append("PHONE_DETECTED")

        if book_detected == "Yes":
            active_violations.append("BOOK_DETECTED")

        if person_count > 1:
            active_violations.append("MULTIPLE_FACE")

        if eye_direction != "CENTER":
            active_violations.append("LOOKING_AWAY")

        risk_score = calculate_risk_score(active_violations)
        risk_level = get_risk_level(risk_score)

        # Handle capturing reference face embedding
        if capture_button:
            ref_emb = get_face_embedding(frame)
            if ref_emb is not None:
                st.session_state.ref_embedding = ref_emb
                st.sidebar.success("Reference face registered!")
                capture_placeholder.empty()
                st.rerun()
            else:
                st.sidebar.error("No face detected for reference capture.")

        # --- PROCESS 3: InsightFace Verification (Runs EVERY 20th Frame) ---
        if st.session_state.ref_embedding is not None:
            if frame_count % 40 == 0 or frame_count == 1:
                live_emb = get_face_embedding(frame)
                if live_emb is not None:
                    similarity = cosine_similarity(st.session_state.ref_embedding, live_emb)
                    if similarity > 0.45:
                        cached_verification_status = "Verified"
                    else:
                        cached_verification_status = "Not Verified"
                else:
                    cached_verification_status = "Face Not Detected"
        else:
            cached_verification_status = "No Reference Face"

        # --- PROCESS 4: In-Memory Risk scoring ---
        violations = []
        if phone_detected == "Yes":
            violations.append("PHONE")
        if face_count > 1:
            violations.append("MULTIPLE_FACE")
        if eye_direction in ["LEFT", "RIGHT"] or head_direction in ["LEFT", "RIGHT", "UP", "DOWN"]:
            violations.append("LOOKING_AWAY")
        if cached_verification_status == "Not Verified":
            violations.append("IDENTITY_FAIL")

        # Sum risk score
        risk_score = 0
        for v in violations:
            if v == "PHONE": risk_score += 40
            elif v == "MULTIPLE_FACE": risk_score += 50
            elif v == "LOOKING_AWAY": risk_score += 10
            elif v == "IDENTITY_FAIL": risk_score += 30

        # Output Risk level status string
        if risk_score <= 20: risk_level = "SAFE"
        elif risk_score <= 50: risk_level = "WARNING"
        else: risk_level = "HIGH RISK"

        # Display Frame in Streamlit
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        video_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)

        # active_violations = []

        # if phone_detected == "Yes":
        #     active_violations.append("PHONE_DETECTED")

        # if book_detected == "Yes":
        #     active_violations.append("BOOK_DETECTED")

        # if person_count > 1:
        #     active_violations.append("MULTIPLE_FACE")

        # if eye_direction != "CENTER":
        #     active_violations.append("LOOKING_AWAY")

        # risk_score = calculate_risk_score(active_violations)
        # risk_level = get_risk_level(risk_score)

        risk_score = 0
        risk_level = "SAFE"
        # Update metrics dynamically inside placeholders
        m_faces.metric("Face Count", face_count)
        m_eye.metric("Eye Direction", eye_direction)
        m_head.metric("Head Direction", head_direction)
        m_blink.metric("Blink Count", liveness.get("blink_count", 0))
        m_liveness.metric("Liveness Status", "PASS" if liveness.get("live") else "WAITING")
        m_verify.metric("Identity Verification", cached_verification_status)
        m_phone.metric("Phone Detection", phone_detected)
        m_book.metric("Book Detection", book_detected)
        m_person.metric("Person Count", person_count)
        m_risk.metric("Risk Score", f"{risk_score} ({risk_level})")

    cap.release()
else:
    # Off state placeholder configurations
    m_faces.metric("Face Count", "0")
    m_eye.metric("Eye Direction", "CENTER")
    m_head.metric("Head Direction", "CENTER")
    m_blink.metric("Blink Count", "0")
    m_liveness.metric("Liveness Status", "WAITING")
    m_verify.metric("Identity Verification", "Disabled")
    m_phone.metric("Phone Detection", "No")
    m_book.metric("Book Detection", "No")
    m_person.metric("Person Count", "0")
    m_risk.metric("Risk Score", "0 (SAFE)")
    video_placeholder.info("Proctoring camera feed is turned off.")