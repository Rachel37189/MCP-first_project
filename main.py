"""
main.py - MCP Focus Manager
מנהל ריכוז אישי עם ממשק גרפי וכלי MCP
"""

import asyncio
from fastmcp import FastMCP
from time import time
import tkinter as tk
from tkinter import messagebox
import psutil
from datetime import datetime
from collections import defaultdict
import csv
import winsound  # For sound notifications on Windows

# --- הגדרות ---
BLOCKED_APPS = ["gmail", "chrome", "firefox", "outlook"]

# --- משתנים גלובליים ---
session_start = None
focus_time = 0
running = False
interruptions = 0
current_task = ''
detected_distractions = set()  # Track which apps we've already warned about

# --- פונקציות עזר ---
def check_for_distractions():
    """בדיקת תהליכים מסיחים - mreturn True/False"""
    for proc in psutil.process_iter(attrs=['pid', 'name']):
        try:
            process_name = proc.info['name'].lower()
            for blocked_app in BLOCKED_APPS:
                if blocked_app in process_name:
                    return True, blocked_app
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False, None

def celebrate_success():
    """Celebrate completion of focus session without distractions with applause and encouraging message"""
    global interruptions
    
    # Play applause sound
    try:
        # Clap/applause sound - repeated beeps
        for _ in range(3):
            winsound.Beep(1000, 200)  # Frequency, Duration
            winsound.Beep(1200, 200)
            winsound.Beep(1400, 300)
    except:
        pass
    
    # Show encouraging message
    if interruptions == 0:
        msg = f"🎉 Congratulations! 🎉\n\n✅ You completed '{current_task}' successfully!\n\n⏱️ Focus Time: {int(focus_time // 60)} minutes\n\n🚫 Distractions: ZERO!\n\nYou are amazing! 💪"
        try:
            messagebox.showinfo("Focus Success!", msg)
        except:
            reminder_label.config(text="🎉 Success! You completed with zero distractions! 💪")
    else:
        msg = f"✅ Well done! You completed '{current_task}'!\n\n⏱️ Focus Time: {int(focus_time // 60)} minutes\n📊 You were interrupted {interruptions} times.\n\nKeep improving! 💪"
        try:
            messagebox.showinfo("Focus Complete", msg)
        except:
            reminder_label.config(text="✅ Focus complete! Keep up the great work! 💪")

def notify_distraction(app_name):
    """Show notification every time user tries to open a distracted app during focus"""
    if running:
        minutes = int(focus_time // 60)
        msg = f"⚠️ You are in the middle of focus!\n\nTask: {current_task}\nFocus Time: {minutes} minutes\n\nYou tried to open: {app_name.upper()}\nPlease close it and continue focusing!"
        try:
            # Make a beeping sound to alert
            winsound.Beep(800, 300)  # Low beep for distraction alert
            messagebox.showwarning("Focus Session Active", msg)
        except:
            # If GUI context is not available, just update the label
            reminder_label.config(text=f"⚠️ Distraction detected: {app_name}! Stay focused!")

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

# --- פונקציות ממשק ---
def start_focus():
    """התחלת סשן פוקוס"""
    global session_start, running, current_task, focus_time, interruptions, detected_distractions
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
        detected_distractions = set()  # Reset detected apps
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
        has_distraction, app_name = check_for_distractions()
        if has_distraction:
            reminder_label.config(text=f"⚠️ Distraction detected: {app_name}! Stay focused!")
            notify_distraction(app_name)
            interruptions += 1
        if focus_time >= duration * 60:
            celebrate_success()  # Show celebration with applause and encouraging message
            stop_focus()
            focus_label.config(text="הפוקוס הסתיים! כל הכבוד!")
        else:
            root.after(1000, lambda: update_focus_time(duration))

def stop_focus():
    """סיום סשן פוקוס ושמירת נתונים"""
    global running, session_start, focus_time, interruptions, current_task, detected_distractions
    if running:
        running = False
        detected_distractions = set()
        end_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        start_time = datetime.fromtimestamp(session_start).strftime('%Y-%m-%d %H:%M:%S')
        duration_minutes = focus_time / 60
        log_session(current_task, start_time, end_time, duration_minutes, interruptions)
        focus_label.config(text="הפוקוס הסתיים!")
        start_button.config(state=tk.NORMAL)
        stop_button.config(state=tk.DISABLED)
        show_summary()

# --- MCP TOOLS ---
mcp = FastMCP("focus-manager")

async def _start_focus_session(task_name: str, duration: int) -> dict:
    """Start a new focus session and track time."""
    global session_start, focus_time, running, current_task, interruptions
    session_start = time()
    focus_time = 0
    running = True
    current_task = task_name
    interruptions = 0
    return {"message": f"Started focus session for task '{task_name}' for {duration} minutes."}

async def _update_focus_time_tool() -> dict:
    """Update focus time as the session progresses."""
    global session_start, focus_time
    if session_start is not None:
        focus_time = (time() - session_start) / 60
        return {"focus_time_minutes": focus_time}
    return {"message": "No active focus session."}

async def _send_focus_reminder() -> dict:
    """Send a gentle reminder to stay focused."""
    if session_start is not None:
        return {"reminder": "Stay focused on your task!"}
    return {"message": "No active focus session."}

async def _end_focus_session() -> dict:
    """End the focus session and log the time."""
    global session_start, focus_time, running, current_task, interruptions
    if session_start is not None:
        session_duration = time() - session_start
        end_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        start_time = datetime.fromtimestamp(session_start).strftime('%Y-%m-%d %H:%M:%S')
        duration_minutes = session_duration / 60
        log_session(current_task, start_time, end_time, duration_minutes, interruptions)
        session_start = None
        running = False
        return {"message": f"Focus session ended. Total time: {session_duration:.2f} seconds."}
    return {"message": "No active focus session."}

async def _get_session_status() -> dict:
    """Get current focus session status"""
    if session_start is not None and running:
        elapsed_minutes = focus_time / 60
        return {
            "status": "ACTIVE",
            "task": current_task,
            "elapsed_minutes": round(elapsed_minutes, 2),
            "interruptions": interruptions,
            "blocked_apps": BLOCKED_APPS
        }
    return {
        "status": "INACTIVE",
        "message": "No active focus session",
        "blocked_apps": BLOCKED_APPS
    }

async def _get_focus_stats() -> dict:
    """Get focus statistics from the session log"""
    stats = defaultdict(lambda: {'duration': 0, 'sessions': 0, 'interruptions': 0})
    try:
        with open('focus_sessions.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 5:
                    task, start, end, duration, interruptions_count = row
                    date = start.split(' ')[0]
                    stats[date]['duration'] += float(duration)
                    stats[date]['sessions'] += 1
                    stats[date]['interruptions'] += int(interruptions_count)
    except FileNotFoundError:
        pass
    
    # Format the stats for output
    formatted_stats = {}
    total_duration = 0
    total_sessions = 0
    total_interruptions = 0
    
    for date, data in stats.items():
        formatted_stats[date] = {
            "duration_minutes": round(data['duration'], 2),
            "sessions": data['sessions'],
            "interruptions": data['interruptions']
        }
        total_duration += data['duration']
        total_sessions += data['sessions']
        total_interruptions += data['interruptions']
    
    return {
        "daily_stats": formatted_stats,
        "total_duration_minutes": round(total_duration, 2),
        "total_sessions": total_sessions,
        "total_interruptions": total_interruptions
    }

# Alias for direct calling in tests
start_focus_session = _start_focus_session
update_focus_time_tool = _update_focus_time_tool
send_focus_reminder = _send_focus_reminder
end_focus_session = _end_focus_session
get_session_status = _get_session_status
get_focus_stats = _get_focus_stats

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
async def start_focus_session_mcp(task_name: str, duration: int) -> dict:
    """MCP TOOL: Start a new focus session"""
    return await _start_focus_session(task_name, duration)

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
async def update_focus_time_tool_mcp() -> dict:
    """MCP TOOL: Update focus time"""
    return await _update_focus_time_tool()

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
async def send_focus_reminder_mcp() -> dict:
    """MCP TOOL: Send focus reminder"""
    return await _send_focus_reminder()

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
async def end_focus_session_mcp() -> dict:
    """MCP TOOL: End focus session"""
    return await _end_focus_session()

@mcp.tool(description="""
Get the current focus session status.

Use when:
- You want to check if a focus session is active.
- You need to get real-time information about the current session.
- You want to check current task, elapsed time, and interruptions.

Inputs:
- None (uses global session state)

Returns:
- status: "ACTIVE" or "INACTIVE"
- task: Current task name (if active)
- elapsed_minutes: Time spent focusing (if active)
- interruptions: Number of detected distractions (if active)
- blocked_apps: List of apps that trigger notifications
""")
async def get_session_status_mcp() -> dict:
    """MCP TOOL: Get current focus session status"""
    return await _get_session_status()

@mcp.tool(description="""
Get focus session statistics from the log.

Use when:
- You want to analyze focus trends and productivity.
- You need to generate productivity reports.
- You want to see daily, weekly, or overall statistics.

Inputs:
- None (reads from focus_sessions.csv)

Returns:
- daily_stats: Dictionary with date as key, containing duration, sessions, and interruptions.
- total_duration_minutes: Total focus time across all sessions.
- total_sessions: Total number of focus sessions.
- total_interruptions: Total distractions detected across all sessions.
""")
async def get_focus_stats_mcp() -> dict:
    """MCP TOOL: Get focus statistics"""
    return await _get_focus_stats()

if __name__ == "__main__":
    #root.mainloop()
    mcp.run()



