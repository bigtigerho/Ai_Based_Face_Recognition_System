"""
Configuration file for Face Recognition Attendance System
"""
import os

# Get the base directory of the application
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define paths relative to the application directory
STATIC_DIR = os.path.join(BASE_DIR, 'static')
DATA_DIR = os.path.join(STATIC_DIR, 'data')
STORAGE_DIR = os.path.join(BASE_DIR, 'storage')
IMAGES_DIR = os.path.join(BASE_DIR, 'Images')
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')

# Create all directories if they don't exist
for directory in [STATIC_DIR, DATA_DIR, STORAGE_DIR, IMAGES_DIR, UPLOAD_DIR]:
    os.makedirs(directory, exist_ok=True)

# File paths
KNOWN_FACE_IDS_FILE = os.path.join(STORAGE_DIR, 'known_face_ids.pickle')
KNOWN_FACE_ENCODINGS_FILE = os.path.join(STORAGE_DIR, 'known_face_encodings.pickle')
ID_IDX_FILE = os.path.join(STORAGE_DIR, 'id_idx.json')
ATTENDANCE_CSV_FILE = os.path.join(DATA_DIR, 'attendance.csv')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
