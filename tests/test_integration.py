# tests/test_integration.py
import unittest
import os
from main import start_focus_session, update_focus_time_tool, send_focus_reminder, end_focus_session, log_session, show_summary, get_session_status, get_focus_stats
import asyncio
import csv

class TestIntegration(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.log_file = 'focus_sessions.csv'
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

    async def test_full_focus_flow(self):
        # Start session
        res = await start_focus_session("משימת אינטגרציה", 1)
        self.assertIn("message", res)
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
        # Check log file
        with open(self.log_file, 'r', encoding='utf-8') as f:
            rows = list(csv.reader(f))
            self.assertGreaterEqual(len(rows), 1)
            self.assertEqual(rows[-1][0], "משימת אינטגרציה")

    async def test_status_and_stats_flow(self):
        # Check status before session
        res_before = await get_session_status()
        self.assertEqual(res_before["status"], "INACTIVE")
        
        # Start session
        await start_focus_session("סטטוס בדיקה", 1)
        
        # Check status during session
        res_during = await get_session_status()
        self.assertEqual(res_during["status"], "ACTIVE")
        self.assertEqual(res_during["task"], "סטטוס בדיקה")
        
        # End session
        await end_focus_session()
        
        # Get stats
        stats = await get_focus_stats()
        self.assertIn("total_sessions", stats)
        self.assertGreaterEqual(stats["total_sessions"], 1)

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
