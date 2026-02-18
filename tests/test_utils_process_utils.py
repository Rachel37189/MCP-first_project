# tests/test_utils_process_utils.py
import unittest
from utils.process_utils import check_for_distractions

class TestProcessUtils(unittest.TestCase):
    def test_check_for_distractions_returns_bool(self):
        # לא ניתן לשלוט בתהליכים, רק לוודא שהפונקציה מחזירה בוליאן
        result = check_for_distractions()
        self.assertIn(result, [True, False])

if __name__ == '__main__':
    unittest.main()
