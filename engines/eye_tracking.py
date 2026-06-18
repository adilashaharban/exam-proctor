def get_eye_direction(face_landmarks):

    try:

        # LEFT EYE
        left_eye_left = face_landmarks.landmark[33].x
        left_eye_right = face_landmarks.landmark[133].x

        left_iris = face_landmarks.landmark[468].x

        left_ratio = (
            (left_iris - left_eye_left)
            /
            (left_eye_right - left_eye_left)
        )

        # RIGHT EYE
        right_eye_left = face_landmarks.landmark[362].x
        right_eye_right = face_landmarks.landmark[263].x

        right_iris = face_landmarks.landmark[473].x

        right_ratio = (
            (right_iris - right_eye_left)
            /
            (right_eye_right - right_eye_left)
        )

        ratio = (left_ratio + right_ratio) / 2

        if ratio < 0.35:
            return "LEFT"

        elif ratio > 0.65:
            return "RIGHT"

        else:
            return "CENTER"

    except:
        return "CENTER"