import cv2
import mediapipe as mp
from engines.eye_tracking import get_eye_direction
from engines.liveness import detect_liveness
from engines.head_pose import estimate_head_pose

mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Cache to avoid reinstantiating MediaPipe FaceMesh objects repeatedly
_face_mesh_cache = {}

def get_face_mesh_instance(max_num_faces: int):
    """Retrieves or creates a cached FaceMesh instance for the specified max_num_faces."""
    if max_num_faces not in _face_mesh_cache:
        _face_mesh_cache[max_num_faces] = mp_face_mesh.FaceMesh(
            max_num_faces=max_num_faces,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    return _face_mesh_cache[max_num_faces]

def process_face_mesh(frame, max_num_faces: int = 2):
    """Processes face mesh landmarks, draws the mesh on the frame,
    and returns face_count, eye_direction, head_direction, and liveness status.
    """
    eye_direction = "CENTER"
    head_direction = "CENTER"
    face_count = 0
    liveness = {
        "ear": 0.0,
        "blink_count": 0,
        "live": False
    }

    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Get FaceMesh instance from cache
    face_mesh = get_face_mesh_instance(max_num_faces)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        face_count = len(results.multi_face_landmarks)
        
        # Process the primary (first detected) face for detailed proctoring metrics
        primary_face = results.multi_face_landmarks[0]
        eye_direction = get_eye_direction(primary_face)
        liveness = detect_liveness(primary_face)
        head_direction = estimate_head_pose(primary_face, w, h)

        # Draw landmarks for all detected faces up to max_num_faces
        for face_landmarks in results.multi_face_landmarks:
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_tesselation_style()
            )
            
            # Also draw contours (eyes, brows, face outline) for visual excellence
            mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_contours_style()
            )

    return frame, face_count, eye_direction, head_direction, liveness