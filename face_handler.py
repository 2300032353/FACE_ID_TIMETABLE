import cv2
import numpy as np
import os
import pickle

DATA_DIR = "data"
TRAINER_FILE = os.path.join(DATA_DIR, "trainer.yml")
NAMES_FILE = os.path.join(DATA_DIR, "names.pickle")

class FaceHandler:
    def __init__(self):
        # Initialize LBPH Face Recognizer
        # Check if cv2.face is available
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            print("Error: cv2.face not found. Please install opencv-contrib-python.")
            # Fallback or exit? For now, let's assume it works as we installed contrib
            raise

        # Load Haar Cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        self.names = {} # ID -> Name
        self.next_id = 0
        self.load_encodings()

    def load_encodings(self):
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            
        # Load Names
        if os.path.exists(NAMES_FILE):
            try:
                with open(NAMES_FILE, 'rb') as f:
                    data = pickle.load(f)
                    self.names = data.get("names", {})
                    self.next_id = data.get("next_id", 0)
            except Exception as e:
                print(f"Error loading names: {e}")
                self.names = {}
                self.next_id = 0
        
        # Load Model
        if os.path.exists(TRAINER_FILE):
            try:
                self.recognizer.read(TRAINER_FILE)
            except Exception as e:
                print(f"Error loading trainer: {e}")

    def save_encodings(self):
        # Save Model
        self.recognizer.write(TRAINER_FILE)
        # Save Names
        with open(NAMES_FILE, 'wb') as f:
            pickle.dump({"names": self.names, "next_id": self.next_id}, f)

    def register_face(self, name, image_frame):
        gray = cv2.cvtColor(image_frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) == 0:
            return False, "No face detected"
        
        if len(faces) > 1:
            return False, "Multiple faces detected. Please ensure only one person is in frame."
            
        (x, y, w, h) = faces[0]
        face_roi = gray[y:y+h, x:x+w]
        
        # Assign new ID
        new_id = self.next_id
        self.names[new_id] = name
        self.next_id += 1
        
        # Update recognizer
        try:
            # LBPH update requires a list of images and list of labels
            self.recognizer.update([face_roi], np.array([new_id]))
        except Exception as e:
            # If update fails (e.g. uninitialized), try train
            # Note: OpenCV LBPH often needs to be trained with at least one image first before update works,
            # but usually update() handles it if it's the first call on an empty model?
            # Actually, read() initializes it. If no file, it's empty.
            # train() overwrites. update() adds.
            # If empty, we should use train().
            try:
                self.recognizer.train([face_roi], np.array([new_id]))
            except Exception as e2:
                print(f"Error training model: {e2}")
                return False, f"Error registering face: {e2}"
            
        self.save_encodings()
        
        return True, "Face registered successfully"

    def recognize_faces(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        locations = []
        names = []
        
        for (x, y, w, h) in faces:
            # Format expected by main.py: (top, right, bottom, left)
            # OpenCV gives (x, y, w, h) -> top=y, right=x+w, bottom=y+h, left=x
            locations.append((y, x+w, y+h, x))
            
            face_roi = gray[y:y+h, x:x+w]
            
            name = "Unknown"
            try:
                label, confidence = self.recognizer.predict(face_roi)
                # Confidence in LBPH: 0 is perfect match.
                # Threshold usually around 50-80?
                # Let's say < 100 is acceptable.
                if confidence < 80:
                    name = self.names.get(label, "Unknown")
                else:
                    name = "Unknown"
            except Exception:
                # Model likely not trained yet
                name = "Unknown"
                
            names.append(name)
            
        return locations, names
