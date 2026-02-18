"""
main.py - MCP Focus Manager
מנהל ריכוז אישי עם ממשק גרפי וכלי MCP
"""

import asyncio
from fastmcp import FastMCP
from time import time
import tkinter as tk
import psutil
from datetime import datetime
from collections import defaultdict
import csv

# --- הגדרות ---
BLOCKED_APPS = ["gmail", "chrome", "firefox", "outlook"]

# --- משתנים גלובליים ---
session_start = None
focus_time = 0
running = False
interruptions = 0
current_task = ''

# --- פונקציות עזר ---
def check_for_distractions():
    """בדיקת תהליכים מסיחים"""
    for proc in psutil.process_iter(attrs=['pid', 'name']):
        try:
            process_name = proc.info['name'].lower()
            for blocked_app in BLOCKED_APPS:
                if blocked_app in process_name:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False

def log_session(task, start_time, end_time, duration, interruptions):
    """שמירת סשן לקובץ CSV"""
    with open('focus_sessions.csv', 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([task, start_time, end_time, duration, interruptions])

def show_summary():
    """הצגת סיכום יומי/שבועי"""
    summary = defaultdict(lambda: {'duration': 0, 'sessions': 0, 'interruptions': 0})
    try:
        with open('focus_sessions.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                task, start, end, duration, interruptions = row
                date = start.split(' ')[0]
                summary[date]['duration'] += float(duration)
                summary[date]['sessions'] += 1
                summary[date]['interruptions'] += int(interruptions)
    except FileNotFoundError:
        pass
    summary_text = 'סיכום יומי/שבועי:\n'
    for date, data in summary.items():
        summary_text += f"{date}: {data['sessions']} סשנים, {data['duration']:.1f} דקות, {data['interruptions']} הפסקות\n"
    summary_label.config(text=summary_text)

# --- ממשק גרפי ---
root = tk.Tk()
root.title("מנהל ריכוז אישי")

task_entry = tk.Entry(root, font=("Helvetica", 14))
task_entry.pack(pady=5)
task_entry.insert(0, "משימה")
duration_entry = tk.Entry(root, font=("Helvetica", 14))
duration_entry.pack(pady=5)
duration_entry.insert(0, "25")

focus_label = tk.Label(root, text="לא נמצא סשן פעיל", font=("Helvetica", 16))
focus_label.pack(pady=20)

time_label = tk.Label(root, text="פוקוס: 00:00", font=("Helvetica", 24))
time_label.pack(pady=10)

reminder_label = tk.Label(root, text="", font=("Helvetica", 14), fg="red")
reminder_label.pack(pady=10)

summary_label = tk.Label(root, text="", font=("Helvetica", 12), fg="blue")
summary_label.pack(pady=10)

start_button = tk.Button(root, text="התחל פוקוס", font=("Helvetica", 14), command=lambda: start_focus())
start_button.pack(pady=10)

stop_button = tk.Button(root, text="סיים פוקוס", font=("Helvetica", 14), command=lambda: stop_focus(), state=tk.DISABLED)
stop_button.pack(pady=10)

summary_button = tk.Button(root, text="הצג סיכום", font=("Helvetica", 12), command=lambda: show_summary())
summary_button.pack(pady=5)

# --- פונקציות ממשק ---
def start_focus():
    """התחלת סשן פוקוס"""
    global session_start, running, current_task, focus_time, interruptions
    if not running:
        current_task = task_entry.get()
        try:
            duration = int(duration_entry.get())
        except ValueError:
            duration = 25
        session_start = time()
        running = True
        focus_time = 0
        interruptions = 0
        start_button.config(state=tk.DISABLED)
        stop_button.config(state=tk.NORMAL)
        update_focus_time(duration)
        focus_label.config(text=f"פוקוס פעיל: {current_task}")
        reminder_label.config(text="")

def update_focus_time(duration):
    """עדכון טיימר פוקוס בזמן אמת"""
    global session_start, focus_time, running, interruptions
    if running:
        focus_time = time() - session_start
        minutes = int(focus_time // 60)
        seconds = int(focus_time % 60)
        time_label.config(text=f"פוקוס: {minutes:02d}:{seconds:02d}")
        if check_for_distractions():
            reminder_label.config(text="Stay focused! Avoid opening distracting apps.")
            interruptions += 1
        if focus_time >= duration * 60:
            stop_focus()
            focus_label.config(text="הפוקוס הסתיים! כל הכבוד!")
        else:
            root.after(1000, lambda: update_focus_time(duration))

def stop_focus():
    """סיום סשן פוקוס ושמירת נתונים"""
    global running, session_start, focus_time, interruptions, current_task
    if running:
        running = False
        end_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        start_time = datetime.fromtimestamp(session_start).strftime('%Y-%m-%d %H:%M:%S')
        duration_minutes = focus_time / 60
        log_session(current_task, start_time, end_time, duration_minutes, interruptions)
        focus_label.config(text="הפוקוס הסתיים!")
        start_button.config(state=tk.NORMAL)
        stop_button.config(state=tk.DISABLED)
        show_summary()

# --- הפעלת חלון ---
root.mainloop()

# --- MCP TOOLS ---
mcp = FastMCP("focus-manager")

@mcp.tool(description="""
Start a new focus session and track time.

Use when:
- You want to begin a focused work session for a specific task.
- You need to record the start time, task name, and reset focus/interruptions counters.

Inputs:
- task_name: Name of the task to focus on.
- duration: Duration in minutes for the focus session.

Returns:
- message: Confirmation that the session started.
""")
async def start_focus_session(task_name: str, duration: int) -> dict:
    """MCP TOOL: Start a new focus session"""
    global session_start, focus_time, running, current_task, interruptions
    session_start = time()
    focus_time = 0
    running = True
    current_task = task_name
    interruptions = 0
    return {"message": f"Started focus session for task '{task_name}' for {duration} minutes."}

@mcp.tool(description="""
Update focus time as the session progresses.

Use when:
- You want to monitor the elapsed focus time during an active session.
- Useful for real-time progress tracking and reminders.

Inputs:
- None (uses global session state)

Returns:
- focus_time_minutes: Elapsed focus time in minutes.
- message: If no session is active.
""")
async def update_focus_time_tool() -> dict:
    """MCP TOOL: Update focus time"""
    global session_start, focus_time
    if session_start is not None:
        focus_time = (time() - session_start) / 60
        return {"focus_time_minutes": focus_time}
    return {"message": "No active focus session."}

@mcp.tool(description="""
Send a gentle reminder to stay focused.

Use when:
- You want to nudge the user to remain focused during a session.
- Useful for periodic reminders or when distractions are detected.

Inputs:
- None (uses global session state)

Returns:
- reminder: Reminder message if session is active.
- message: If no session is active.
""")
async def send_focus_reminder() -> dict:
    """MCP TOOL: Send focus reminder"""
    if session_start is not None:
        return {"reminder": "Stay focused on your task!"}
    return {"message": "No active focus session."}

@mcp.tool(description="""
End the focus session and log the time.

Use when:
- You want to finish a focus session and record its duration.
- Useful for logging session data and generating progress summaries.

Inputs:
- None (uses global session state)

Returns:
- message: Confirmation and total session time.
- message: If no session is active.
""")
async def end_focus_session() -> dict:
    """MCP TOOL: End focus session"""
    global session_start, focus_time, running, current_task, interruptions
    if session_start is not None:
        session_duration = time() - session_start
        session_start = None
        running = False
        return {"message": f"Focus session ended. Total time: {session_duration:.2f} seconds."}
    return {"message": "No active focus session."}

if __name__ == "__main__":
    mcp.run()



