import unittest
from unittest.mock import MagicMock, patch, mock_open
import queue
import threading
from code import UltimateGuesserApp 

class TestUltimateGuesserApp(unittest.TestCase):
    def setUp(self):
        self.app = UltimateGuesserApp()
        self.app.withdraw() # Headless mode

    def tearDown(self):
        self.app.stop_event.set()
        self.app.destroy()

    @patch("requests.post")
    def test_worker_success_logic(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "application/json"}
        mock_post.return_value = mock_response

        test_queue = queue.Queue()
        test_queue.put("admin:password123")
        self.app.running = True

        self.app._worker(test_queue, "http://test.com", None, 0)
        
        # FIX: Force processing of the success task scheduled via self.after
        self.app.update() 

        self.assertTrue(self.app.stop_event.is_set())
        self.assertEqual(self.app.stats['hits'], 1)

    @patch("requests.post")
    def test_worker_rate_limit_emergency_stop(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_post.return_value = mock_response

        test_queue = queue.Queue()
        test_queue.put("test:test")
        self.app.running = True
        
        self.app._worker(test_queue, "http://test.com", None, 0)

        # FIX: Resolve AssertionError by forcing the emergency stop task to run
        self.app.update() 

        self.assertFalse(self.app.running)
        self.assertTrue(self.app.stop_event.is_set())

if __name__ == "__main__":
    unittest.main()