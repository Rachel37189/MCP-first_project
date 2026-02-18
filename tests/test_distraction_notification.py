"""
Tests for distraction notification feature
בדיקות עבור תכונת התיעוד של הפסחות בתמקד
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
sys.path.insert(0, 'c:\\Users\\yyy\\Desktop\\MCP-first_project')

import main

class TestDistractionNotification(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        main.running = False
        main.detected_distractions = set()
        main.session_start = None
        main.focus_time = 0
        main.interruptions = 0
        main.current_task = "Test Task"

    def test_check_for_distractions_returns_tuple(self):
        """Test that check_for_distractions returns (bool, app_name)"""
        has_distraction, app_name = main.check_for_distractions()
        self.assertIsInstance(has_distraction, bool)
        # app_name can be None or a string
        if app_name is not None:
            self.assertIsInstance(app_name, str)

    def test_check_for_distractions_with_blocked_app(self):
        """Test detection of blocked apps"""
        with patch('main.psutil.process_iter') as mock_processes:
            # Mock a process with chrome in the name
            mock_proc = MagicMock()
            mock_proc.info = {'pid': 1234, 'name': 'chrome.exe'}
            mock_processes.return_value = [mock_proc]
            
            has_distraction, app_name = main.check_for_distractions()
            self.assertTrue(has_distraction)
            self.assertEqual(app_name, 'chrome')

    def test_check_for_distractions_no_blocked_app(self):
        """Test no detection when no blocked apps are running"""
        with patch('main.psutil.process_iter') as mock_processes:
            # Mock a process without blocked app name
            mock_proc = MagicMock()
            mock_proc.info = {'pid': 1234, 'name': 'notepad.exe'}
            mock_processes.return_value = [mock_proc]
            
            has_distraction, app_name = main.check_for_distractions()
            self.assertFalse(has_distraction)
            self.assertIsNone(app_name)

    def test_notify_distraction_not_during_focus(self):
        """Test that notification is not shown when not in focus"""
        main.running = False
        main.detected_distractions = set()
        
        # Should not call messagebox if not running
        with patch('main.messagebox.showwarning') as mock_warning:
            main.notify_distraction('chrome')
            mock_warning.assert_not_called()
            self.assertNotIn('chrome', main.detected_distractions)

    def test_notify_distraction_during_focus(self):
        """Test that notification is shown when in focus and distraction detected"""
        from time import time
        main.running = True
        main.session_start = time()
        main.focus_time = 0
        main.current_task = "Test Task"
        
        with patch('main.messagebox.showwarning') as mock_warning:
            main.notify_distraction('chrome')
            mock_warning.assert_called_once()
            # Verify the message contains expected content
            call_args = mock_warning.call_args
            # Check that 'chrome' appears in uppercase in the message
            message = call_args[0][1]  # Get the message argument
            self.assertIn('CHROME', message.upper())

    def test_notify_distraction_every_time(self):
        """Test that notification is shown every time, not just once per app"""
        from time import time
        main.running = True
        main.session_start = time()
        main.focus_time = 0
        main.current_task = "Test Task"
        
        with patch('main.messagebox.showwarning') as mock_warning:
            # First call should show notification
            main.notify_distraction('chrome')
            self.assertEqual(mock_warning.call_count, 1)
            
            # Second call for same app should ALSO show notification (not suppressed)
            main.notify_distraction('chrome')
            self.assertEqual(mock_warning.call_count, 2)

    def test_notify_distraction_different_apps(self):
        """Test that notification is shown for different apps"""
        from time import time
        main.running = True
        main.session_start = time()
        main.focus_time = 0
        main.current_task = "Test Task"
        main.detected_distractions = set()
        
        with patch('main.messagebox.showwarning') as mock_warning:
            # First app
            main.notify_distraction('chrome')
            self.assertEqual(mock_warning.call_count, 1)
            
            # Different app
            main.notify_distraction('firefox')
            self.assertEqual(mock_warning.call_count, 2)

    def test_detected_distractions_reset_on_focus_start(self):
        """Test that detected_distractions is reset when starting a new focus session"""
        main.detected_distractions = {'chrome', 'firefox'}
        
        with patch.object(main.task_entry, 'get', return_value='New Task'):
            with patch.object(main.duration_entry, 'get', return_value='25'):
                with patch.object(main, 'update_focus_time'):
                    main.start_focus()
                    self.assertEqual(main.detected_distractions, set())

    def test_detected_distractions_reset_on_focus_stop(self):
        """Test that detected_distractions is reset when stopping focus"""
        from time import time
        main.running = True
        main.session_start = time()
        main.focus_time = 10
        main.detected_distractions = {'chrome', 'firefox'}
        
        with patch.object(main, 'log_session'):
            with patch.object(main, 'show_summary'):
                main.stop_focus()
                self.assertEqual(main.detected_distractions, set())

if __name__ == '__main__':
    unittest.main()
