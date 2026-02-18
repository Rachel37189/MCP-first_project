# services/session_service.py
import csv
from datetime import datetime

class SessionService:
    def __init__(self, log_file='focus_sessions.csv'):
        self.log_file = log_file

    def log_session(self, task, start_time, end_time, duration, interruptions):
        with open(self.log_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([task, start_time, end_time, duration, interruptions])

    def get_summary(self):
        summary = {}
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    task, start, end, duration, interruptions = row
                    date = start.split(' ')[0]
                    if date not in summary:
                        summary[date] = {'duration': 0, 'sessions': 0, 'interruptions': 0}
                    summary[date]['duration'] += float(duration)
                    summary[date]['sessions'] += 1
                    summary[date]['interruptions'] += int(interruptions)
        except FileNotFoundError:
            pass
        return summary
