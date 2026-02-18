# tests/test_session_service.py
import unittest
import os
from services.session_service import SessionService

class TestSessionService(unittest.TestCase):
    def setUp(self):
        self.log_file = 'test_focus_sessions.csv'
        self.service = SessionService(log_file=self.log_file)
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

    def test_log_and_summary(self):
        self.service.log_session('משימה', '2026-02-18 10:00:00', '2026-02-18 10:25:00', 25, 2)
        self.service.log_session('משימה2', '2026-02-18 11:00:00', '2026-02-18 11:25:00', 25, 1)
        summary = self.service.get_summary()
        self.assertIn('2026-02-18', summary)
        self.assertEqual(summary['2026-02-18']['sessions'], 2)
        self.assertEqual(summary['2026-02-18']['interruptions'], 3)
        self.assertAlmostEqual(summary['2026-02-18']['duration'], 50)

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
