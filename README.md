# Face ID Timetable Viewer

This project implements a real-time face recognition system that displays a personalized timetable for the recognized user.

## Features
- **Real-time Face Recognition**: Identifies users via webcam.
- **Dynamic Timetable Display**: Shows the schedule for the current day for the recognized person.
- **Registration System**: Easy GUI button to register new faces.
- **Attendance Logging**: Automatically logs attendance to a CSV file.
- **Multiple Registrations**: You can register the same person multiple times (e.g., with/without glasses) to improve accuracy.

## Prerequisites

You need Python installed. This project relies on `face_recognition`, `opencv-python`, and `tkinter`.

### Important Note on `dlib` (Windows)
The `face_recognition` library depends on `dlib`. Installing `dlib` on Windows can sometimes require Visual Studio C++ build tools.
If `pip install face-recognition` fails, try installing a pre-compiled wheel for dlib first, or ensure you have CMake and VS C++ tools installed.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the main application:
   ```bash
   python main.py
   ```

2. **Register a Face**:
   - Click "Register New Face".
   - Enter the name (e.g., "Student A").
   - Ensure the person is looking at the camera.
   - Click OK.

3. **View Timetable**:
   - Once registered, whenever that person appears in the camera view, their timetable for the current day will appear on the right panel.
   - If the face is unknown, it will prompt to register.

4. **Edit Timetables**:
   - Timetables are stored in `data/timetables.json`.
   - You can manually edit this JSON file to add schedules for "Monday", "Tuesday", etc.
   - Default structure is created for new users.

## Project Structure
- `main.py`: The main GUI application.
- `face_handler.py`: Handles face detection and encoding storage.
- `timetable_manager.py`: Manages reading/writing the JSON schedules.
- `attendance_logger.py`: Logs when a user is seen to `data/attendance.csv`.
- `data/`: Stores `encodings.pickle`, `timetables.json`, and `attendance.csv`.
