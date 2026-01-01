import tkinter as tk
from tkinter import messagebox, simpledialog
import cv2
from PIL import Image, ImageTk
import datetime
import threading

# Import our modules
from face_handler import FaceHandler
import timetable_manager
import attendance_logger

class FaceIDApp:
    def __init__(self, window, window_title="Face ID Timetable Viewer"):
        self.window = window
        self.window.title(window_title)
        self.window.geometry("1000x600")

        # Initialize Face Handler
        self.face_handler = FaceHandler()

        # Camera Setup
        self.video_source = 0 # Default webcam
        self.vid = cv2.VideoCapture(self.video_source)
        
        if not self.vid.isOpened():
             messagebox.showerror("Error", "Unable to open video source")
             self.window.destroy()
             return

        # UI Layout
        # Left side: Camera Feed
        self.left_frame = tk.Frame(window, width=640, height=480, bg="black")
        self.left_frame.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.left_frame, width=640, height=480, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Right side: Timetable & Controls
        self.right_frame = tk.Frame(window, width=300, bg="#f0f0f0")
        self.right_frame.pack(side=tk.RIGHT, padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Status / Name Label
        self.name_label = tk.Label(self.right_frame, text="Detecting...", font=("Helvetica", 18, "bold"), bg="#f0f0f0")
        self.name_label.pack(pady=20)

        # Timetable Display
        self.timetable_text = tk.Text(self.right_frame, height=15, width=40, font=("Consolas", 10))
        self.timetable_text.pack(pady=10, padx=10)
        self.timetable_text.insert(tk.END, "Waiting for face...")
        self.timetable_text.config(state=tk.DISABLED)

        # Buttons
        self.btn_register = tk.Button(self.right_frame, text="Register New Face", command=self.register_face, font=("Helvetica", 12), bg="#4CAF50", fg="white")
        self.btn_register.pack(pady=20, fill=tk.X, padx=20)

        self.btn_quit = tk.Button(self.right_frame, text="Quit", command=self.window.quit, font=("Helvetica", 12), bg="#f44336", fg="white")
        self.btn_quit.pack(pady=5, fill=tk.X, padx=20)

        # State variables
        self.current_frame = None
        self.last_recognized_name = None
        self.delay = 15 # ms
        self.is_registering = False

        # Start loop
        self.update()

    def update(self):
        ret, frame = self.vid.read()
        if ret:
            self.current_frame = frame
            
            # 1. Recognize Faces
            # We copy frame for drawing boxes without affecting the raw frame used for registration/logic
            display_frame = frame.copy()
            
            # Only run recognition if not currently in a modal dialogue (simple check)
            if not self.is_registering:
                locations, names = self.face_handler.recognize_faces(frame)
                
                # Draw boxes and names
                for (top, right, bottom, left), name in zip(locations, names):
                    # Draw box
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(display_frame, (left, top), (right, bottom), color, 2)
                    cv2.rectangle(display_frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                    font = cv2.FONT_HERSHEY_DUPLEX
                    cv2.putText(display_frame, name, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)

                    # Update Info Panel if it's the primary face (first one)
                    self.update_info_panel(name)

            # Convert to ImageTk format
            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            self.photo = ImageTk.PhotoImage(image=Image.fromarray(display_frame))
            self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)

        self.window.after(self.delay, self.update)

    def update_info_panel(self, name):
        if name == self.last_recognized_name:
            return # Avoid flickering/re-rendering if same person
        
        self.last_recognized_name = name
        self.name_label.config(text=name)

        self.timetable_text.config(state=tk.NORMAL)
        self.timetable_text.delete(1.0, tk.END)

        if name == "Unknown":
            self.timetable_text.insert(tk.END, "Face not registered.\nPlease register to see timetable.")
            self.name_label.config(fg="red")
        else:
            self.name_label.config(fg="green")
            
            # Log Attendance
            marked, msg = attendance_logger.mark_attendance(name)
            if marked:
                print(msg) # Optional: could show a toast
            
            # Get Timetable
            schedule = timetable_manager.get_todays_timetable(name)
            
            if schedule is None:
                 self.timetable_text.insert(tk.END, "No timetable found for this user.")
            elif not schedule:
                 self.timetable_text.insert(tk.END, "No classes scheduled for today!")
            else:
                today = datetime.datetime.now().strftime("%A")
                self.timetable_text.insert(tk.END, f"--- {today}'s Schedule ---\n\n")
                for entry in schedule:
                    self.timetable_text.insert(tk.END, f"Time: {entry['time']}\n")
                    self.timetable_text.insert(tk.END, f"Subj: {entry['subject']}\n")
                    if entry.get('room'):
                        self.timetable_text.insert(tk.END, f"Room: {entry['room']}\n")
                    self.timetable_text.insert(tk.END, "-"*30 + "\n")

        self.timetable_text.config(state=tk.DISABLED)

    def register_face(self):
        self.is_registering = True
        
        # Ask for name
        name = simpledialog.askstring("Register", "Enter Name of the Person:")
        
        if name:
            if self.current_frame is not None:
                success, message = self.face_handler.register_face(name, self.current_frame)
                if success:
                    # Create empty timetable
                    created = timetable_manager.create_empty_timetable(name)
                    msg_extra = "Timetable created." if created else "Timetable already exists."
                    messagebox.showinfo("Success", f"{message}\n{msg_extra}")
                    
                    # Reload face handler (if needed, but our list is in-memory so it's fine)
                else:
                    messagebox.showerror("Error", message)
        
        self.is_registering = False

    def __del__(self):
        if self.vid.isOpened():
            self.vid.release()

if __name__ == "__main__":
    # Create Data Directory if not exists
    import os
    if not os.path.exists("data"):
        os.makedirs("data")

    root = tk.Tk()
    app = FaceIDApp(root, "Face ID Timetable Viewer")
    root.mainloop()
