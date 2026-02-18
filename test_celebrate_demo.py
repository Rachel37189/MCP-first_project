"""
בדיקה ישירה של celebrate_success()
כדי לשמוע את הכפיים!
"""

import sys
sys.path.insert(0, 'c:\\Users\\yyy\\Desktop\\MCP-first_project')

import main
from time import time

print("=" * 60)
print("🎉 בדיקת כפיים וחגיגה!")
print("=" * 60)

# הגדרות לבדיקה
print("\n📝 התחלת סטאטאס...")
main.running = True
main.session_start = time()
main.current_task = "בדיקת כפיים"
main.interruptions = 0  # בלי הסחות!
main.focus_time = 1500  # 25 דקות

print(f"✅ משימה: {main.current_task}")
print(f"✅ זמן עבודה: {int(main.focus_time // 60)} דקות")
print(f"✅ הסחות: {main.interruptions}")

print("\n" + "=" * 60)
print("🔊 עכשיו אתה צריך לשמוע כפיים...")
print("=" * 60 + "\n")

# קרא ל-celebrate_success
try:
    main.celebrate_success()
    print("\n✅ הבדיקה בוצעה בהצלחה!")
except Exception as e:
    print(f"❌ שגיאה: {e}")

print("\n" + "=" * 60)
print("✨ סיימנו! שמעת את הכפיים? 👏👏👏")
print("=" * 60)
