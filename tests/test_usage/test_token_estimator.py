import pytest

from app.services.token_estimator import TokenEstimator
from app.schemas.chat import ChatMessage


@pytest.fixture
def estimator():
    return TokenEstimator()


def test_count_messages(estimator):
    messages = [ChatMessage(role="user", content="Hello, world!")]
    count = estimator.count_messages(messages, "gpt-4o")
    assert count > 0


def test_estimate_usage(estimator):
    messages = [ChatMessage(role="user", content="Hi")]
    usage = estimator.estimate_usage(messages, "Hello there!", "gpt-4o")
    assert usage.prompt_tokens > 0
    assert usage.completion_tokens > 0
    assert usage.total_tokens == usage.prompt_tokens + usage.completion_tokens
    assert usage.is_estimated is True
