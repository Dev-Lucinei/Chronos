import pytest
import time
from unittest.mock import Mock, patch
from agent_tools.api.retry_decorator import retry_with_backoff

class TestRetryDecorator:
    def test_successful_execution(self):
        mock_func = Mock(return_value="success")
        decorated = retry_with_backoff()(mock_func)
        
        result = decorated()
        
        assert result == "success"
        assert mock_func.call_count == 1

    def test_retry_on_exception(self):
        # Fail twice, then succeed
        mock_func = Mock(side_effect=[ValueError("Fail 1"), ValueError("Fail 2"), "success"])
        mock_func.__name__ = "mock_func"
        
        # Use small backoff for speed
        decorated = retry_with_backoff(max_retries=3, backoff_factor=0.01, exceptions=(ValueError,))(mock_func)
        
        result = decorated()
        
        assert result == "success"
        assert mock_func.call_count == 3

    def test_max_retries_exceeded(self):
        mock_func = Mock(side_effect=ValueError("Persistent fail"))
        mock_func.__name__ = "mock_func"
        
        decorated = retry_with_backoff(max_retries=2, backoff_factor=0.01, exceptions=(ValueError,))(mock_func)
        
        with pytest.raises(ValueError):
            decorated()
            
        assert mock_func.call_count == 3 # Initial + 2 retries

    @patch('agent_tools.api.gemini_api._switch_api_key')
    def test_quota_error_triggers_key_switch(self, mock_switch):
        mock_switch.return_value = True
        
        # Simulate quota error
        quota_error = Exception("429 Quota exceeded")
        mock_func = Mock(side_effect=[quota_error, "success"])
        mock_func.__name__ = "mock_func"
        
        decorated = retry_with_backoff(max_retries=2, backoff_factor=0.01)(mock_func)
        
        result = decorated()
        
        assert result == "success"
        assert mock_switch.called
        assert mock_func.call_count == 2
