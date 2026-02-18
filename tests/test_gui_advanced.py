# tests/test_gui_advanced.py
import unittest
import tkinter as tk
from unittest.mock import patch
import main

class TestGUIAdvanced(unittest.TestCase):
    def setUp(self):
        self.root = main.root
        self.task_entry = main.task_entry
        self.duration_entry = main.duration_entry
        self.start_button = main.start_button
        self.stop_button = main.stop_button
        self.focus_label = main.focus_label
        self.time_label = main.time_label
        self.reminder_label = main.reminder_label
        # Reset global state
        main.running = False
        main.session_start = None
        main.interruptions = 0

    def test_start_and_stop_focus(self):
        with patch('main.update_focus_time'):  # Mock to avoid root.after() issues
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, "GUI אינטגרציה")
            self.duration_entry.delete(0, tk.END)
            self.duration_entry.insert(0, "1")
            main.start_focus()
            self.assertEqual(self.start_button['state'], tk.DISABLED)
            self.assertEqual(self.stop_button['state'], tk.NORMAL)
            self.assertIn("פוקוס פעיל", self.focus_label['text'])
            main.stop_focus()
            self.assertEqual(self.start_button['state'], tk.NORMAL)
            self.assertEqual(self.stop_button['state'], tk.DISABLED)
            self.assertIn("הפוקוס הסתיים", self.focus_label['text'])

    def test_reminder_label(self):
        self.reminder_label.config(text="בדיקת תזכורת")
        self.assertIn("בדיקת תזכורת", self.reminder_label['text'])

    def tearDown(self):
        # Reset state after test
        main.running = False
        main.session_start = None
        main.interruptions = 0

if __name__ == '__main__':
    unittest.main()
