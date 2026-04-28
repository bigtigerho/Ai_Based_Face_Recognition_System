"""
Mock face_recognition module for testing when real dlib/face_recognition cannot be installed.
This allows the Flask app to run and display the web interface.
"""

# Mock face_recognition.api module
class MockFaceRecognition:
    def load_image_file(self, path):
        """Mock load image"""
        return None
    
    def face_encodings(self, image, face_locations=None):
        """Mock face encodings"""
        return []
    
    def face_locations(self, image):
        """Mock face locations"""
        return []
    
    def compare_faces(self, known_encodings, face_encoding, tolerance=0.6):
        """Mock face comparison"""
        return []
    
    def face_distance(self, known_encodings, face_encoding):
        """Mock face distance"""
        return []

# Create module-level instance
api = MockFaceRecognition()
