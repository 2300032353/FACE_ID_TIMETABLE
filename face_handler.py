import face_recognition
import pickle
import os
import cv2
import numpy as np

ENCODINGS_FILE = os.path.join("data", "encodings.pickle")

class FaceHandler:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_encodings()

    def load_encodings(self):
        if os.path.exists(ENCODINGS_FILE):
            try:
                with open(ENCODINGS_FILE, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data["encodings"]
                    self.known_face_names = data["names"]
            except Exception as e:
                print(f"Error loading encodings: {e}")
                self.known_face_encodings = []
                self.known_face_names = []
        else:
            self.known_face_encodings = []
            self.known_face_names = []

    def save_encodings(self):
        data = {
            "encodings": self.known_face_encodings,
            "names": self.known_face_names
        }
        with open(ENCODINGS_FILE, 'wb') as f:
            pickle.dump(data, f)

    def register_face(self, name, image_frame):
        # Convert BGR (OpenCV) to RGB (face_recognition)
        rgb_image = cv2.cvtColor(image_frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        boxes = face_recognition.face_locations(rgb_image)
        if not boxes:
            return False, "No face detected"
        
        if len(boxes) > 1:
            return False, "Multiple faces detected. Please ensure only one person is in frame."

        # Compute encoding
        encodings = face_recognition.face_encodings(rgb_image, boxes)
        if not encodings:
            return False, "Could not encode face"

        # Add to known list
        self.known_face_encodings.append(encodings[0])
        self.known_face_names.append(name)
        
        # Save to file
        self.save_encodings()
        
        return True, "Face registered successfully"

    def recognize_faces(self, frame):
        # Resize frame for faster processing (optional, can adjust scale)
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.5)
            name = "Unknown"
            
            # Use the known face with the smallest distance to the new face
            face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]

            face_names.append(name)
        
        # Scale back up face locations
        scaled_locations = []
        for (top, right, bottom, left) in face_locations:
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4
            scaled_locations.append((top, right, bottom, left))

        return scaled_locations, face_names
