# tests/test_gui_mock.py
import unittest
from unittest.mock import patch, MagicMock
import main

class TestGUIMock(unittest.TestCase):
    @patch('tkinter.Entry')
    @patch('tkinter.Button')
    @patch('tkinter.Label')
    def test_start_focus_with_mock(self, MockLabel, MockButton, MockEntry):
        # יצירת אובייקטים מדומים
        mock_entry = MagicMock()
        mock_entry.get.return_value = "משימה מוקינג"
        mock_duration = MagicMock()
        mock_duration.get.return_value = "2"
        main.task_entry = mock_entry
        main.duration_entry = mock_duration
        main.start_button = MagicMock()
        main.stop_button = MagicMock()
        main.focus_label = MagicMock()
        main.reminder_label = MagicMock()
        # קריאה לפונקציה
        main.start_focus()
        # בדיקה שהפוקוס התחיל
        main.start_button.config.assert_called_with(state='disabled')
        main.stop_button.config.assert_called_with(state='normal')
        main.focus_label.config.assert_any_call(text="פוקוס פעיל: משימה מוקינג")

if __name__ == '__main__':
    unittest.main()
