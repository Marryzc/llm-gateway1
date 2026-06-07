import tiktoken

from app.schemas.chat import ChatMessage, TokenUsage


class TokenEstimator:
    def __init__(self, default_model: str = "gpt-4o") -> None:
        self.default_model = default_model

    def _get_encoding(self, model: str):
        try:
            return tiktoken.encoding_for_model(model)
        except KeyError:
            return tiktoken.get_encoding("cl100k_base")

    def count_messages(self, messages: list[ChatMessage], model: str) -> int:
        encoding = self._get_encoding(model)
        total = 0
        for message in messages:
            content = message.content
            if isinstance(content, str):
                total += len(encoding.encode(content))
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and "text" in part:
                        total += len(encoding.encode(str(part["text"])))
        return total

    def count_text(self, text: str, model: str) -> int:
        encoding = self._get_encoding(model)
        return len(encoding.encode(text))

    def estimate_usage(
        self,
        messages: list[ChatMessage],
        completion_text: str,
        model: str,
    ) -> TokenUsage:
        prompt_tokens = self.count_messages(messages, model)
        completion_tokens = self.count_text(completion_text, model)
        return TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            is_estimated=True,
        )


token_estimator = TokenEstimator()
