import cv2
import streamlit as st

from engines.face_mesh import process_face_mesh
from engines.face_recognition import count_faces
from engines.browser_security import (
    get_browser_data,
    get_window_size,
    read_clipboard,
    detect_dual_monitor,
    detect_virtual_machine,
    detect_remote_desktop
)

st.set_page_config(
    page_title="AI Proctoring System",
    layout="wide"
)

st.title("AI Proctoring Dashboard")

# Browser Information
browser_data = get_browser_data()

st.subheader("Browser Security")
st.write(browser_data)

# Placeholders
video_placeholder = st.empty()

face_status = st.empty()
eye_placeholder = st.empty()
multi_face_placeholder = st.empty()

blink_placeholder = st.empty()
live_placeholder = st.empty()

window_placeholder = st.empty()
clipboard_placeholder = st.empty()
monitor_placeholder = st.empty()
vm_placeholder = st.empty()

# Webcam
cap = cv2.VideoCapture(0)

while cap.isOpened():

    success, frame = cap.read()

    if not success:
        st.error("Camera not detected")
        break

    # Face Recognition Module
    total_faces = count_faces(frame)

    # Face Mesh + Eye Tracking + Liveness
    frame, face_count, eye_direction, liveness = process_face_mesh(frame)

    # Browser Security
    size = get_window_size()
    monitor_data = detect_dual_monitor()
    clipboard_data = read_clipboard()
    vm_data = detect_virtual_machine()

    # Convert BGR -> RGB
    frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    # Webcam Feed
    video_placeholder.image(
        frame,
        channels="RGB",
        width="stretch"
    )

    # Face Metrics
    face_status.metric(
        "Faces Detected",
        face_count
    )

    multi_face_placeholder.metric(
        "Total Faces",
        total_faces
    )

    eye_placeholder.metric(
        "Eye Direction",
        eye_direction
    )

    blink_placeholder.metric(
        "Blink Count",
        liveness["blink_count"]
    )

    live_placeholder.metric(
        "Liveness",
        "PASS" if liveness["live"] else "WAITING"
    )

    # Window Size
    if size:
        window_placeholder.metric(
            "Window Width",
            size.get("width", 0)
        )

    # Clipboard
    clipboard_placeholder.write(
        f"Clipboard: {clipboard_data}"
    )

    # Dual Monitor Heuristic
    if monitor_data:

        screen_width = monitor_data.get(
            "screenWidth",
            0
        )

        if screen_width > 3000:

            monitor_placeholder.error(
                "Possible Dual Monitor Setup"
            )

        else:

            monitor_placeholder.success(
                "Single Monitor"
            )

    # VM Heuristic
    possible_vm = False

    vm_keywords = [
        "VMware",
        "VirtualBox",
        "QEMU",
        "Hyper-V"
    ]

    if vm_data:

        user_agent = str(
            vm_data.get(
                "userAgent",
                ""
            )
        )

        platform = str(
            vm_data.get(
                "platform",
                ""
            )
        )

        combined = (
            user_agent +
            platform
        )

        for keyword in vm_keywords:

            if keyword.lower() in combined.lower():

                possible_vm = True
                break

    if possible_vm:

        vm_placeholder.error(
            "Possible Virtual Machine"
        )

    else:

        vm_placeholder.success(
            "No VM Indicators"
        )

cap.release()