# tests/test_performance.py
import unittest
import time
from main import log_session
import os
import csv

class TestPerformance(unittest.TestCase):
    def setUp(self):
        self.log_file = 'focus_sessions.csv'
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

    def test_log_session_performance(self):
        start = time.time()
        for i in range(1000):
            log_session(f'משימה{i}', '2026-02-18 10:00:00', '2026-02-18 10:25:00', 25, 2)
        end = time.time()
        self.assertLess(end - start, 5)  # כל 1000 סשנים בפחות מ-5 שניות
        with open(self.log_file, 'r', encoding='utf-8') as f:
            rows = list(csv.reader(f))
            self.assertEqual(len(rows), 1000)

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
