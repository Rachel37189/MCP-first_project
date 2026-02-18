# utils/process_utils.py
import psutil

def check_for_distractions(blocked_apps=None):
    if blocked_apps is None:
        blocked_apps = ["gmail", "chrome", "firefox", "outlook"]
    for proc in psutil.process_iter(attrs=['pid', 'name']):
        try:
            process_name = proc.info['name'].lower()
            for blocked_app in blocked_apps:
                if blocked_app in process_name:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False
