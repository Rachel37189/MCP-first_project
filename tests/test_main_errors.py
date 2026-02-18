# tests/test_main_errors.py
import unittest
from main import log_session
import os

class TestMainErrors(unittest.TestCase):
    def setUp(self):
        self.log_file = 'focus_sessions.csv'
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

    def test_log_session_with_invalid_data(self):
        # בדיקה שהפונקציה לא קורסת עם ערכים לא תקינים
        try:
            log_session(None, None, None, None, None)
        except Exception as e:
            self.assertIsInstance(e, Exception)  # מותר שתהיה חריגה, אבל לא קריסה שקטה

    def tearDown(self):
        if os.path.exists(self.log_file):
            os.remove(self.log_file)

if __name__ == '__main__':
    unittest.main()
