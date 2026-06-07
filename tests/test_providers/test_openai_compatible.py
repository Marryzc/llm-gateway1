import pytest

from app.providers.openai_compatible import OpenAICompatibleProvider


@pytest.fixture
def provider():
    return OpenAICompatibleProvider()


def test_parse_usage(provider):
    response = {
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 20,
            "total_tokens": 30,
        }
    }
    usage = provider.parse_usage(response)
    assert usage is not None
    assert usage.prompt_tokens == 10
    assert usage.completion_tokens == 20
    assert usage.total_tokens == 30
    assert usage.is_estimated is False


def test_parse_usage_missing(provider):
    assert provider.parse_usage({}) is None
