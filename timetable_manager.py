import json
import os
import datetime

DATA_FILE = os.path.join("data", "timetables.json")

def load_timetables():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def save_timetables(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def get_timetable(name):
    data = load_timetables()
    return data.get(name, None)

def get_todays_timetable(name):
    data = load_timetables()
    user_schedule = data.get(name)
    if not user_schedule:
        return None
    
    today = datetime.datetime.now().strftime("%A")  # e.g., "Monday"
    return user_schedule.get(today, [])

def create_empty_timetable(name):
    data = load_timetables()
    if name in data:
        return False # Already exists
    
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    data[name] = {day: [] for day in days}
    save_timetables(data)
    return True

def add_schedule_entry(name, day, time_slot, subject, room=""):
    data = load_timetables()
    if name not in data:
        return False
    
    if day not in data[name]:
        data[name][day] = []
        
    entry = {
        "time": time_slot,
        "subject": subject,
        "room": room
    }
    data[name][day].append(entry)
    # Sort by time might be complex without standard format, appending for now
    save_timetables(data)
    return True
