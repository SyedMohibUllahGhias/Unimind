"""Central provider factory. Agents never import vendor SDKs directly."""
from functools import lru_cache
from django.conf import settings

@lru_cache(maxsize=4)
def get_provider(provider_name: str):
    name = provider_name.strip().lower()
    if name == 'gemini':
        from .gemini import GeminiProvider
        return GeminiProvider(settings.GEMINI_API_KEY, settings.LLM_REQUEST_TIMEOUT)
    if name in {'anthropic', 'claude'}:
        from .anthropic import AnthropicProvider
        return AnthropicProvider(settings.ANTHROPIC_API_KEY, settings.LLM_REQUEST_TIMEOUT)
    raise ValueError(f'Unsupported LLM provider: {provider_name}. Use gemini or anthropic.')

def get_agent_model(agent_name: str):
    """Return (provider, model) for supervisor or validator."""
    if agent_name == 'supervisor':
        return settings.SUPERVISOR_LLM_PROVIDER, settings.SUPERVISOR_LLM_MODEL
    if agent_name == 'validator':
        return settings.VALIDATION_LLM_PROVIDER, settings.VALIDATION_LLM_MODEL
    raise ValueError(f'Unknown agent: {agent_name}')

def generate_text(agent_name: str, *, system: str, prompt: str) -> str:
    provider_name, model = get_agent_model(agent_name)
    return get_provider(provider_name).generate_text(model=model, system=system, prompt=prompt)

def generate_json(agent_name: str, *, system: str, prompt: str, schema=None) -> dict:
    provider_name, model = get_agent_model(agent_name)
    provider=get_provider(provider_name)
    if schema is not None and provider_name == 'gemini':
        return provider.generate_json(model=model,system=system,prompt=prompt,schema=schema)
    return provider.generate_json(model=model, system=system, prompt=prompt)
