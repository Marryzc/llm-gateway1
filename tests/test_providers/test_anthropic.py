import pytest

from app.providers.anthropic import AnthropicProvider


@pytest.fixture
def provider():
    return AnthropicProvider()


def test_parse_usage(provider):
    response = {
        "usage": {
            "input_tokens": 15,
            "output_tokens": 25,
        }
    }
    usage = provider.parse_usage(response)
    assert usage is not None
    assert usage.prompt_tokens == 15
    assert usage.completion_tokens == 25
    assert usage.total_tokens == 40


def test_to_anthropic_payload(provider):
    from app.schemas.chat import ChatCompletionRequest, ChatMessage

    request = ChatCompletionRequest(
        model="claude-3-5-sonnet-20241022",
        messages=[
            ChatMessage(role="system", content="You are helpful."),
            ChatMessage(role="user", content="Hello"),
        ],
    )
    payload = provider._to_anthropic_payload(request)
    assert payload["model"] == "claude-3-5-sonnet-20241022"
    assert payload["system"] == "You are helpful."
    assert len(payload["messages"]) == 1
    assert payload["messages"][0]["role"] == "user"
