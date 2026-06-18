import cv2
import mediapipe as mp
from engines.eye_tracking import get_eye_direction
from engines.liveness import detect_liveness

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=2,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles


def process_face_mesh(frame):
    eye_direction = "CENTER"
    face_count = 0
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    face_count = 0

    liveness = {
        "ear": 0,
        "blink_count": 0,
        "live": False
    }

    if results.multi_face_landmarks:
        face_count = len(results.multi_face_landmarks)
        eye_direction = "CENTER"
        for face_landmarks in results.multi_face_landmarks:

            eye_direction = get_eye_direction(face_landmarks)

            liveness = detect_liveness(face_landmarks)

            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=
                mp_drawing_styles.get_default_face_mesh_tesselation_style()
            )

    return frame, face_count, eye_direction,liveness