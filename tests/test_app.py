import unittest
import json
import os
import sys
from unittest.mock import patch, MagicMock

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app


class TestApp(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_index_route(self):
        """Test that the index route returns the index.html template"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'WireGuard', response.data)

    @patch('views.SQSService')
    @patch('views.redis_client')
    def test_email_route_success(self, mock_redis, mock_sqs_service):
        """Test that the email route processes valid email addresses"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.send.return_value = "test-token-123"
        mock_sqs_service.get_instance.return_value = mock_instance

        # Setup Redis mock
        mock_redis.set.return_value = True

        # Test
        response = self.client.post(
            '/email',
            data=json.dumps({'email': 'test@example.com'}),
            content_type='application/json'
        )

        # Verify
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['token'], 'test-token-123')

        # Verify cookie is set
        self.assertIn('user_token', response.headers.getlist('Set-Cookie')[0])
        self.assertIn('test-token-123', response.headers.getlist('Set-Cookie')[0])

        # Verify SQS and Redis calls
        mock_instance.send.assert_called_once_with('test@example.com')
        mock_redis.set.assert_called_once_with('user:test-token-123', 'test@example.com')

    def test_email_route_missing_email(self):
        """Test that the email route returns an error for missing email"""
        response = self.client.post(
            '/email',
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)

    def test_email_route_missing_json(self):
        """Test that the email route returns an error for missing JSON"""
        response = self.client.post('/email')
        # 415 is the correct status code for unsupported media type
        self.assertEqual(response.status_code, 415)
        # For 415 responses, Flask might not return JSON, so we just check the status code

    def test_download_route_missing_token(self):
        """Test that the download route returns an error for missing token"""
        response = self.client.get('/download')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)

    @patch('os.path.exists')
    @patch('os.makedirs')
    @patch('builtins.open', new_callable=unittest.mock.mock_open)
    @patch('router.send_file')
    def test_download_route_success(self, mock_send_file, mock_open, mock_makedirs, mock_exists):
        """Test that the download route returns a file for valid token"""
        # Setup mocks
        mock_exists.return_value = False
        mock_send_file.return_value = "mocked file response"

        # Test
        response = self.client.get('/download?token=test-token-123')

        # Verify
        # os.path.exists is called multiple times, including for log files
        self.assertTrue(mock_exists.call_count >= 1)
        # Verify it was called with 'certificates' at least once
        mock_exists.assert_any_call('certificates')
        mock_makedirs.assert_called_once()
        mock_open.assert_called_once()
        mock_send_file.assert_called_once()


if __name__ == '__main__':
    unittest.main()
