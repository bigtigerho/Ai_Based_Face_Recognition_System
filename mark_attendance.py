try:
    import face_recognition
except ImportError:
    try:
        from face_recognition_mock import api as face_recognition
    except ImportError:
        face_recognition = None

import cv2
import pickle
import os
import csv
import numpy as np
from datetime import datetime
from config import STORAGE_DIR, DATA_DIR


KNOWN_FACE_IDS_FILE = os.path.join(STORAGE_DIR, 'known_face_ids.pickle')
KNOWN_FACE_ENCODINGS_FILE = os.path.join(STORAGE_DIR, 'known_face_encodings.pickle')
ATTENDANCE_CSV_FILE = os.path.join(DATA_DIR, 'attendance.csv')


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


def _save_attendance_record(student_id):
    os.makedirs(os.path.dirname(ATTENDANCE_CSV_FILE), exist_ok=True)
    header = ['Student ID', 'Date', 'Time of Entry']
    file_exists = os.path.exists(ATTENDANCE_CSV_FILE)
    with open(ATTENDANCE_CSV_FILE, 'a', newline='') as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow(header)
        now = datetime.now()
        date, time = now.strftime('%d/%m/%Y').strip(), now.strftime('%H:%M:%S').strip()
        writer.writerow([student_id, date, time])


def _get_fallback_encoding(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (128, 128))
    hist = cv2.calcHist([resized], [0], None, [128], [0, 256]).flatten()
    return (hist / (np.linalg.norm(hist) + 1e-10)).astype(np.float32)


def _get_encoding_from_image(image):
    if face_recognition is not None:
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_image)
        encodings = face_recognition.face_encodings(rgb_image, face_locations)
        if len(encodings) > 0:
            return encodings[0]
    return _get_fallback_encoding(image)


def _find_best_match(known_encodings, probe_encoding, tolerance=0.5):
    if len(known_encodings) == 0:
        return None
    distances = np.array([np.linalg.norm(np.array(known_encoding) - probe_encoding) for known_encoding in known_encodings])
    best_index = int(np.argmin(distances))
    return best_index if distances[best_index] <= tolerance else None


def mark_your_attendance(image_path):
    if not os.path.exists(image_path):
        return False, 'Uploaded image could not be found.'

    known_face_ids, known_face_encodings = _load_face_data()
    if not known_face_ids or not known_face_encodings:
        return False, 'No registered students found. Please register before marking attendance.'

    image = cv2.imread(image_path)
    if image is None:
        return False, 'Uploaded attendance image is invalid.'

    probe_encoding = _get_encoding_from_image(image)
    if probe_encoding is None or len(probe_encoding) == 0:
        return False, 'No face could be detected in the attendance image. Please upload a clear face photo.'

    match_index = _find_best_match(known_face_encodings, probe_encoding)
    if match_index is None:
        return False, 'Face not matched with any registered student.'

    matched_student = known_face_ids[match_index]
    try:
        _save_attendance_record(matched_student)
        return True, f'Attendance marked successfully for {matched_student}.'
    except Exception as exc:
        return False, f'Could not save attendance record: {exc}'
