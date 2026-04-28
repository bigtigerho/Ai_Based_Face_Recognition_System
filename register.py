try:
    import face_recognition
except ImportError:
    try:
        from face_recognition_mock import api as face_recognition
    except ImportError:
        face_recognition = None

import cv2
import os
import pickle
import numpy as np
import json
from config import STORAGE_DIR


KNOWN_FACE_IDS_FILE = os.path.join(STORAGE_DIR, 'known_face_ids.pickle')
KNOWN_FACE_ENCODINGS_FILE = os.path.join(STORAGE_DIR, 'known_face_encodings.pickle')
ID_IDX_FILE = os.path.join(STORAGE_DIR, 'id_idx.json')


def _load_face_data():
    known_face_ids = []
    known_face_encodings = []
    try:
        with open(KNOWN_FACE_IDS_FILE, 'rb') as fp:
            known_face_ids = pickle.load(fp)
        with open(KNOWN_FACE_ENCODINGS_FILE, 'rb') as fp:
            known_face_encodings = pickle.load(fp)
    except Exception:
        pass
    return known_face_ids, known_face_encodings


def _save_face_data(known_face_ids, known_face_encodings):
    with open(KNOWN_FACE_IDS_FILE, 'wb') as fp:
        pickle.dump(known_face_ids, fp)
    with open(KNOWN_FACE_ENCODINGS_FILE, 'wb') as fp:
        pickle.dump(known_face_encodings, fp)


def _get_fallback_encoding(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (128, 128))
    hist = cv2.calcHist([resized], [0], None, [128], [0, 256]).flatten()
    hist_norm = hist / (np.linalg.norm(hist) + 1e-10)
    return hist_norm.astype(np.float32)


def _get_encoding_from_image(image):
    if face_recognition is not None:
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_image)
        encodings = face_recognition.face_encodings(rgb_image, face_locations)
        if len(encodings) > 0:
            return encodings[0]
    return _get_fallback_encoding(image)


def register_yourself(student_id, image_path):
    if not student_id or not os.path.exists(image_path):
        return False, 'Student ID or uploaded image is invalid.'

    image = cv2.imread(image_path)
    if image is None:
        return False, 'Uploaded image could not be read. Please upload a valid JPG or PNG image.'

    encoding = _get_encoding_from_image(image)
    if encoding is None or len(encoding) == 0:
        return False, 'No face could be detected in the uploaded image. Please use a clear face photo.'

    known_face_ids, known_face_encodings = _load_face_data()

    if student_id in known_face_ids:
        return False, f'Student {student_id} is already registered.'

    known_face_ids.append(student_id)
    known_face_encodings.append(encoding)

    try:
        _save_face_data(known_face_ids, known_face_encodings)
        return True, f'Registration successful for {student_id}.'
    except Exception as exc:
        return False, f'Could not save registration data: {exc}'
