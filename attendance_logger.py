import os
import datetime
import csv

LOG_FILE = os.path.join("data", "attendance.csv")

def mark_attendance(name):
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Date", "Time"])
            
    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    # Check if already marked for today
    already_marked = False
    with open(LOG_FILE, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and len(row) >= 2:
                if row[0] == name and row[1] == date_str:
                    already_marked = True
                    break
    
    if not already_marked:
        with open(LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, date_str, time_str])
        return True, f"Attendance marked for {name} at {time_str}"
    else:
        return False, f"Attendance already marked for {name} today"
