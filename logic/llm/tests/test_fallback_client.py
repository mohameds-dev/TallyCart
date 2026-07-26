from unittest.mock import MagicMock

from logic.llm.fallback_client import FallbackLLMClient


def test_generate_takes_a_prompt_and_returns_the_primary_clients_response():
    primary = MagicMock()
    primary.generate.return_value = 'primary response'
    fallback = MagicMock()

    client = FallbackLLMClient(primary, fallback)
    result = client.generate('some prompt')

    assert result == 'primary response'
    fallback.generate.assert_not_called()


def test_generate_takes_a_primary_that_raises_and_returns_the_fallback_clients_response():
    primary = MagicMock()
    primary.generate.side_effect = Exception('primary failed')
    fallback = MagicMock()
    fallback.generate.return_value = 'fallback response'

    client = FallbackLLMClient(primary, fallback)
    result = client.generate('some prompt')

    assert result == 'fallback response'


def test_generate_takes_a_prompt_and_calls_the_fallback_with_the_same_prompt_when_primary_fails():
    primary = MagicMock()
    primary.generate.side_effect = Exception('primary failed')
    fallback = MagicMock()
    fallback.generate.return_value = 'fallback response'

    client = FallbackLLMClient(primary, fallback)
    client.generate('some prompt')

    fallback.generate.assert_called_once_with('some prompt')
