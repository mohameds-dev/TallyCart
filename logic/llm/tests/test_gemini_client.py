from unittest.mock import MagicMock, patch

from google.genai import errors

from logic.llm.gemini_client import GeminiClient


def test_generate_takes_a_prompt_and_returns_the_stripped_response_text():
    fake_response = MagicMock(text='  {"a": 1}  \n')
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = fake_response
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client):
        client = GeminiClient(api_key='test-key')
        result = client.generate('some prompt')
    assert result == '{"a": 1}'


def test_generate_takes_a_prompt_and_calls_generate_content_with_the_configured_model_and_prompt():
    fake_response = MagicMock(text='ok')
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = fake_response
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client):
        client = GeminiClient(api_key='test-key', model='gemini-2.5-flash')
        client.generate('some prompt')
    fake_client.models.generate_content.assert_called_once_with(model='gemini-2.5-flash', contents='some prompt')


def test_init_takes_no_api_key_and_reads_it_from_the_gemini_api_key_env_var(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'env-key')
    with patch('logic.llm.gemini_client.genai.Client') as mock_client_cls:
        GeminiClient()
    mock_client_cls.assert_called_once_with(api_key='env-key')


def test_init_takes_an_explicit_api_key_and_does_not_use_the_env_var(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'env-key')
    with patch('logic.llm.gemini_client.genai.Client') as mock_client_cls:
        GeminiClient(api_key='explicit-key')
    mock_client_cls.assert_called_once_with(api_key='explicit-key')


def test_generate_retries_on_a_503_server_error_and_returns_the_eventual_success():
    overloaded = errors.ServerError(503, {'message': 'model overloaded', 'status': 'UNAVAILABLE'})
    fake_response = MagicMock(text='ok')
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = [overloaded, overloaded, fake_response]
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client), \
         patch('logic.llm.gemini_client.time.sleep') as mock_sleep:
        client = GeminiClient(api_key='test-key')
        result = client.generate('some prompt')
    assert result == 'ok'
    assert fake_client.models.generate_content.call_count == 3
    assert mock_sleep.call_count == 2


def test_generate_retries_on_a_429_resource_exhausted_error():
    exhausted = errors.ClientError(429, {'message': 'quota exceeded', 'status': 'RESOURCE_EXHAUSTED'})
    fake_response = MagicMock(text='ok')
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = [exhausted, fake_response]
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client), \
         patch('logic.llm.gemini_client.time.sleep'):
        client = GeminiClient(api_key='test-key')
        result = client.generate('some prompt')
    assert result == 'ok'


def test_generate_does_not_retry_on_a_non_retryable_client_error():
    bad_request = errors.ClientError(400, {'message': 'invalid argument', 'status': 'INVALID_ARGUMENT'})
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = bad_request
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client), \
         patch('logic.llm.gemini_client.time.sleep') as mock_sleep:
        client = GeminiClient(api_key='test-key')
        try:
            client.generate('some prompt')
            assert False, 'expected ClientError to propagate'
        except errors.ClientError:
            pass
    assert fake_client.models.generate_content.call_count == 1
    mock_sleep.assert_not_called()


def test_generate_gives_up_and_raises_after_max_retries_are_exhausted():
    overloaded = errors.ServerError(503, {'message': 'model overloaded', 'status': 'UNAVAILABLE'})
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = overloaded
    with patch('logic.llm.gemini_client.genai.Client', return_value=fake_client), \
         patch('logic.llm.gemini_client.time.sleep') as mock_sleep:
        client = GeminiClient(api_key='test-key', max_retries=2)
        try:
            client.generate('some prompt')
            assert False, 'expected ServerError to propagate after retries exhausted'
        except errors.ServerError:
            pass
    assert fake_client.models.generate_content.call_count == 3
    assert mock_sleep.call_count == 2
