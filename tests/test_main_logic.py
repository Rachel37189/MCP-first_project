# tests/test_main_logic.py
import unittest
from main import log_session, show_summary
import os
import csv

class TestMainLogic(unittest.TestCase):
    def setUp(self):
        self.log_file = 'focus_sessions.csv'
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

    def test_log_session(self):
        log_session('משימה', '2026-02-18 10:00:00', '2026-02-18 10:25:00', 25, 2)
        self.assertTrue(os.path.exists(self.log_file))
        with open(self.log_file, 'r', encoding='utf-8') as f:
            rows = list(csv.reader(f))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][0], 'משימה')

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
