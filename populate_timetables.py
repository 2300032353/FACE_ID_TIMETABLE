import timetable_manager
import random

users = ["lohitha", "veda"]
subjects = ["Mathematics", "Physics", "Chemistry", "Computer Science", "English", "History", "Biology"]
rooms = ["Room 101", "Room 102", "Lab A", "Lab B", "Auditorium"]
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
time_slots = ["09:00 - 10:00", "10:00 - 11:00", "11:00 - 12:00", "13:00 - 14:00", "14:00 - 15:00"]

for user in users:
    print(f"Processing user: {user}")
    # Create empty timetable if not exists
    timetable_manager.create_empty_timetable(user)
    
    # Clear existing entries for these users to ensure "random" means new set (optional, but good for re-running)
    # Since the API doesn't support clear, we'll just append. Ideally we might want to reset, but let's assume empty or okay to append.
    # Actually, let's manually clear it in the data first to be clean.
    data = timetable_manager.load_timetables()
    data[user] = {day: [] for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
    timetable_manager.save_timetables(data)

    for day in days:
        # Randomly select 3 to 5 slots
        daily_slots = random.sample(time_slots, k=random.randint(3, 5))
        daily_slots.sort() # Sort by time string roughly works for this format
        
        for slot in daily_slots:
            subject = random.choice(subjects)
            room = random.choice(rooms)
            timetable_manager.add_schedule_entry(user, day, slot, subject, room)
            print(f"  Added {day} {slot}: {subject} ({room})")

print("Timetables populated successfully.")
