"""Provider-neutral LLM contract used by UniMind agents."""
from abc import ABC, abstractmethod
from typing import Any

class LLMProvider(ABC):
    @abstractmethod
    def generate_text(self, *, model: str, system: str, prompt: str) -> str: ...

    @abstractmethod
    def generate_json(self, *, model: str, system: str, prompt: str) -> dict[str, Any]: ...
