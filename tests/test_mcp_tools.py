# tests/test_mcp_tools.py
import unittest
import asyncio
from fastmcp import FastMCP
from time import time

# נייבא את הכלים מתוך main (בהנחה שהכלים מוגדרים שם)
from main import start_focus_session, update_focus_time_tool, send_focus_reminder, end_focus_session, get_session_status, get_focus_stats

class TestMCPTools(unittest.IsolatedAsyncioTestCase):
    async def test_start_and_end_focus_session(self):
        # Start session
        res = await start_focus_session("בדיקה", 1)
        self.assertIn("message", res)
        self.assertIn("Started focus session", res["message"])
        # Update time
        res2 = await update_focus_time_tool()
        self.assertIn("focus_time_minutes", res2)
        # Reminder
        res3 = await send_focus_reminder()
        self.assertIn("reminder", res3)
        # End session
        res4 = await end_focus_session()
        self.assertIn("message", res4)
        self.assertIn("Focus session ended", res4["message"])

    async def test_no_active_session(self):
        # End session if running
        await end_focus_session()
        # Try update/reminder with no session
        res = await update_focus_time_tool()
        self.assertIn("message", res)
        res2 = await send_focus_reminder()
        self.assertIn("message", res2)
        res3 = await end_focus_session()
        self.assertIn("message", res3)

    async def test_get_session_status_inactive(self):
        # Get status when no session is active
        res = await get_session_status()
        self.assertEqual(res["status"], "INACTIVE")
        self.assertIn("blocked_apps", res)

    async def test_get_session_status_active(self):
        # Start a session
        await start_focus_session("Status Test", 5)
        # Get status
        res = await get_session_status()
        self.assertEqual(res["status"], "ACTIVE")
        self.assertEqual(res["task"], "Status Test")
        self.assertIn("elapsed_minutes", res)
        self.assertIn("interruptions", res)
        self.assertIn("blocked_apps", res)
        # Clean up
        await end_focus_session()

    async def test_get_focus_stats(self):
        # Get stats (even if empty)
        res = await get_focus_stats()
        self.assertIn("daily_stats", res)
        self.assertIn("total_duration_minutes", res)
        self.assertIn("total_sessions", res)
        self.assertIn("total_interruptions", res)

if __name__ == '__main__':
    unittest.main()
