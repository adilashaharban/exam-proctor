import math

# Left Eye
LEFT_EYE_TOP = 159
LEFT_EYE_BOTTOM = 145
LEFT_EYE_LEFT = 33
LEFT_EYE_RIGHT = 133

# Right Eye
RIGHT_EYE_TOP = 386
RIGHT_EYE_BOTTOM = 374
RIGHT_EYE_LEFT = 362
RIGHT_EYE_RIGHT = 263

blink_count = 0
closed_frames = 0

EAR_THRESHOLD = 0.22
MIN_CLOSED_FRAMES = 2


def euclidean(p1, p2):
    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


def calculate_ear(face_landmarks):

    left_vertical = euclidean(
        face_landmarks.landmark[LEFT_EYE_TOP],
        face_landmarks.landmark[LEFT_EYE_BOTTOM]
    )

    left_horizontal = euclidean(
        face_landmarks.landmark[LEFT_EYE_LEFT],
        face_landmarks.landmark[LEFT_EYE_RIGHT]
    )

    right_vertical = euclidean(
        face_landmarks.landmark[RIGHT_EYE_TOP],
        face_landmarks.landmark[RIGHT_EYE_BOTTOM]
    )

    right_horizontal = euclidean(
        face_landmarks.landmark[RIGHT_EYE_LEFT],
        face_landmarks.landmark[RIGHT_EYE_RIGHT]
    )

    left_ear = left_vertical / (left_horizontal + 1e-6)
    right_ear = right_vertical / (right_horizontal + 1e-6)

    return (left_ear + right_ear) / 2


def detect_liveness(face_landmarks):

    global blink_count
    global closed_frames

    ear = calculate_ear(face_landmarks)

    if ear < EAR_THRESHOLD:
        closed_frames += 1

    else:

        if closed_frames >= MIN_CLOSED_FRAMES:
            blink_count += 1

        closed_frames = 0

    is_live = blink_count > 0

    return {
        "ear": round(ear, 3),
        "blink_count": blink_count,
        "live": is_live
    }