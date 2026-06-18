import os
import cv2
import numpy as np
from insightface.app import FaceAnalysis

# Initialize model once
app = FaceAnalysis(
    providers=["CPUExecutionProvider"]
)

app.prepare(
    ctx_id=0,
    det_size=(640, 640)
)

EMBEDDINGS_DIR = "database/embeddings"

os.makedirs(EMBEDDINGS_DIR, exist_ok=True)


def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) *
        np.linalg.norm(b)
    )


def get_face_embedding(frame):

    faces = app.get(frame)

    if len(faces) == 0:
        return None

    largest_face = max(
        faces,
        key=lambda f:
        (f.bbox[2] - f.bbox[0]) *
        (f.bbox[3] - f.bbox[1])
    )

    return largest_face.embedding


def register_candidate(frame, candidate_id):

    embedding = get_face_embedding(frame)

    if embedding is None:
        return False

    save_path = os.path.join(
        EMBEDDINGS_DIR,
        f"{candidate_id}.npy"
    )

    np.save(save_path, embedding)

    return True


def verify_candidate(frame, candidate_id):

    stored_path = os.path.join(
        EMBEDDINGS_DIR,
        f"{candidate_id}.npy"
    )

    if not os.path.exists(stored_path):
        return {
            "verified": False,
            "confidence": 0,
            "message": "No registered face"
        }

    live_embedding = get_face_embedding(frame)

    if live_embedding is None:
        return {
            "verified": False,
            "confidence": 0,
            "message": "Face not detected"
        }

    stored_embedding = np.load(stored_path)

    similarity = cosine_similarity(
        stored_embedding,
        live_embedding
    )

    verified = similarity > 0.45

    return {
        "verified": verified,
        "confidence": round(float(similarity), 3),
        "message": (
            "Verified"
            if verified
            else "Not Verified"
        )
    }


def count_faces(frame):

    faces = app.get(frame)

    return len(faces)


def get_face_boxes(frame):

    faces = app.get(frame)

    boxes = []

    for face in faces:

        x1, y1, x2, y2 = map(
            int,
            face.bbox
        )

        boxes.append(
            (x1, y1, x2, y2)
        )

    return boxes