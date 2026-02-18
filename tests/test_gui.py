# tests/test_gui.py
import unittest
import tkinter as tk
from unittest.mock import patch
import main

class TestGUI(unittest.TestCase):
    def setUp(self):
        # שימוש באובייקטים מהמודול הראשי
        self.root = main.root
        self.task_entry = main.task_entry
        self.duration_entry = main.duration_entry
        self.start_button = main.start_button
        self.stop_button = main.stop_button
        self.focus_label = main.focus_label
        # Reset global state
        main.running = False
        main.session_start = None
        main.interruptions = 0

    def test_widgets_exist(self):
        self.assertIsInstance(self.task_entry, tk.Entry)
        self.assertIsInstance(self.duration_entry, tk.Entry)
        self.assertIsInstance(self.start_button, tk.Button)
        self.assertIsInstance(self.stop_button, tk.Button)
        self.assertIsInstance(self.focus_label, tk.Label)

    def test_start_focus_button(self):
        with patch('main.update_focus_time'):  # Mock the update_focus_time to avoid root.after() issues
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, "בדיקת משימה")
            self.duration_entry.delete(0, tk.END)
            self.duration_entry.insert(0, "1")
            main.start_focus()
            self.assertEqual(self.start_button['state'], tk.DISABLED)
            self.assertEqual(self.stop_button['state'], tk.NORMAL)
            self.assertIn("פוקוס פעיל", self.focus_label['text'])

    def tearDown(self):
        # Reset state after test
        main.running = False
        main.session_start = None
        main.interruptions = 0

if __name__ == '__main__':
    unittest.main()
