# tests/test_integration.py
import unittest
import os
from main import start_focus_session, update_focus_time_tool, send_focus_reminder, end_focus_session, log_session, show_summary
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

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
