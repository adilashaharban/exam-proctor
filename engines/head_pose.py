import cv2
import numpy as np

def estimate_head_pose(face_landmarks, img_w: int, img_h: int):
    """Estimates head direction (LEFT, RIGHT, UP, DOWN, CENTER) using 3D face model points and solvePnP."""
    try:
        # 3D model points of a standard face.
        model_points = np.array([
            (0.0, 0.0, 0.0),             # Nose tip
            (0.0, -330.0, -65.0),        # Chin
            (-225.0, 170.0, -135.0),     # Left eye left corner
            (225.0, 170.0, -135.0),      # Right eye right corner
            (-150.0, -150.0, -125.0),    # Left mouth corner
            (150.0, -150.0, -125.0)      # Right mouth corner
        ], dtype=np.float32)

        # 2D points mapped from facial landmarks
        image_points = np.array([
            (face_landmarks.landmark[1].x * img_w, face_landmarks.landmark[1].y * img_h),     # Nose tip
            (face_landmarks.landmark[152].x * img_w, face_landmarks.landmark[152].y * img_h), # Chin
            (face_landmarks.landmark[33].x * img_w, face_landmarks.landmark[33].y * img_h),   # Left eye left corner
            (face_landmarks.landmark[263].x * img_w, face_landmarks.landmark[263].y * img_h), # Right eye right corner
            (face_landmarks.landmark[61].x * img_w, face_landmarks.landmark[61].y * img_h),   # Left mouth corner
            (face_landmarks.landmark[291].x * img_w, face_landmarks.landmark[291].y * img_h)  # Right mouth corner
        ], dtype=np.float32)

        # Camera calibration matrix (assumed simple focal lengths)
        focal_length = img_w
        center = (img_w / 2, img_h / 2)
        camera_matrix = np.array(
            [[focal_length, 0, center[0]],
             [0, focal_length, center[1]],
             [0, 0, 1]], dtype=np.float32
        )

        dist_coeffs = np.zeros((4, 1)) # No lens distortion assumed

        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success:
            return "CENTER"

        # Calculate Euler angles
        rmat, _ = cv2.Rodrigues(rotation_vector)
        sy = np.sqrt(rmat[0,0] * rmat[0,0] + rmat[1,0] * rmat[1,0])
        singular = sy < 1e-6

        if not singular:
            x = np.arctan2(rmat[2,1], rmat[2,2])
            y = np.arctan2(-rmat[2,0], sy)
        else:
            x = np.arctan2(-rmat[1,2], rmat[1,1])
            y = np.arctan2(-rmat[2,0], sy)

        # Convert to degrees
        pitch = x * 180 / np.pi
        yaw = y * 180 / np.pi

        # Direction detection based on angles
        # Adjust thresholds for looking away
        if yaw > 15:
            return "LEFT"
        elif yaw < -15:
            return "RIGHT"
        elif pitch > 15:
            return "UP"
        elif pitch < -10:
            return "DOWN"
        else:
            return "CENTER"

    except Exception as e:
        print(f"Error estimating head pose: {e}")
        return "CENTER"
