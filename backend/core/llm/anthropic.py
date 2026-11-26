import json
from anthropic import Anthropic
from .base import LLMProvider

class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str, timeout: float = 30.0):
        if not api_key:
            raise RuntimeError('ANTHROPIC_API_KEY is required when an Anthropic model is selected.')
        self.client = Anthropic(api_key=api_key, timeout=timeout)

    def _message(self, *, model, system, prompt):
        return self.client.messages.create(
            model=model,
            max_tokens=4096,
            system=system,
            messages=[{'role': 'user', 'content': prompt}],
        )

    def generate_text(self, *, model, system, prompt):
        response = self._message(model=model, system=system, prompt=prompt)
        text = ''.join(block.text for block in response.content if getattr(block, 'type', '') == 'text')
        if not text:
            raise RuntimeError('Anthropic returned an empty response.')
        return text

    def generate_json(self, *, model, system, prompt):
        raw = self.generate_text(
            model=model,
            system=system + '\nReturn only one valid JSON object. Do not use markdown fences.',
            prompt=prompt,
        )
        start, end = raw.find('{'), raw.rfind('}')
        if start < 0 or end < start:
            raise ValueError('Anthropic response did not contain a JSON object.')
        return json.loads(raw[start:end + 1])
