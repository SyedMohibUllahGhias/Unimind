import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from google import genai
from google.genai import types
from .base import LLMProvider

_CLIENTS = {}
_CLIENT_LOCK = threading.Lock()

def _client(api_key, timeout=30.0):
    if not api_key: raise RuntimeError('GEMINI_API_KEY is required when a Gemini model is selected.')
    key=(api_key, float(timeout))
    with _CLIENT_LOCK:
        if key not in _CLIENTS:
            _CLIENTS[key]=genai.Client(api_key=api_key,http_options=types.HttpOptions(timeout=int(timeout*1000)))
        return _CLIENTS[key]


def _to_gemini_schema(json_schema):
    """Convert the project's JSON Schema into Gemini-compatible schema."""

    if not isinstance(json_schema, dict):
        raise TypeError("Expected a JSON Schema dictionary.")

    source_type = json_schema.get("type")
    nullable = False

    # Convert JSON Schema union types, e.g. ["string", "null"].
    if isinstance(source_type, list):
        non_null_types = [item for item in source_type if item != "null"]

        if len(non_null_types) != 1:
            raise ValueError(
                f"Unsupported Gemini schema type union: {source_type}"
            )

        source_type = non_null_types[0]
        nullable = "null" in json_schema["type"]

    # Gemini does not support JSON Schema const directly.
    if source_type is None and "const" in json_schema:
        const_value = json_schema["const"]

        if isinstance(const_value, bool):
            source_type = "boolean"
        elif isinstance(const_value, str):
            source_type = "string"
        else:
            raise ValueError(f"Unsupported schema const: {const_value!r}")

    type_mapping = {
        "object": "OBJECT",
        "array": "ARRAY",
        "string": "STRING",
        "number": "NUMBER",
        "integer": "INTEGER",
        "boolean": "BOOLEAN",
    }

    result = {}

    if source_type:
        if source_type not in type_mapping:
            raise ValueError(f"Unsupported JSON Schema type: {source_type}")

        result["type"] = type_mapping[source_type]

    if nullable:
        result["nullable"] = True

    if "description" in json_schema:
        result["description"] = json_schema["description"]

    if "title" in json_schema:
        result["title"] = json_schema["title"]

    if "enum" in json_schema:
        result["enum"] = json_schema["enum"]

    if "required" in json_schema:
        result["required"] = json_schema["required"]

    if "properties" in json_schema:
        result["properties"] = {
            name: _to_gemini_schema(prop_schema)
            for name, prop_schema in json_schema["properties"].items()
        }

    if "items" in json_schema:
        result["items"] = _to_gemini_schema(json_schema["items"])

    return result


class GeminiProvider(LLMProvider):
    
    def __init__(self, api_key: str, timeout: float = 30.0):
        self.client=_client(api_key,timeout)
    
    def generate_text(self, *, model, system, prompt):
        response=self.client.models.generate_content(model=model,contents=prompt,config=types.GenerateContentConfig(system_instruction=system))
        if not response.text: raise RuntimeError('Gemini returned an empty response.')
        return response.text
    
    def generate_json(self, *, model, system, prompt, schema=None):
        config={'system_instruction':system,'response_mime_type':'application/json'}
        if schema is not None:
            config['response_schema'] = _to_gemini_schema(schema)
        response=self.client.models.generate_content(model=model,contents=prompt,config=types.GenerateContentConfig(**config))
        if not response.text: raise RuntimeError('Gemini returned an empty JSON response.')
        return json.loads(response.text)

def embedding_client(
        api_key: str,
        timeout: float = 30.0
        ): return _client(
            api_key,
            timeout
            )

def embed_text(text, *, api_key, model, dimensions, timeout=30.0):
    response=embedding_client(api_key,timeout).models.embed_content(
        model=model,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=dimensions)
        )
    return response.embeddings[0].values

def _transient(exc):
    text=str(exc).lower(); code=getattr(exc,'status_code',None) or getattr(exc,'code',None)
    return code in (429,500,502,503,504) or any(x in text for x in ('429','500','502','503','504','timeout','timed out'))

def embed_texts(texts, *, api_key, model, dimensions, timeout=30.0, batch=50):
    client=embedding_client(api_key,timeout)
    batches = [
        (batch_index, texts[start:start + batch])
        for batch_index, start in enumerate(range(0, len(texts), batch))
    ]
    results=[None]*len(batches)
    
    def run(entry):
        index,values=entry
        for attempt in range(4):
            try:
                response=client.models.embed_content(model=model,contents=values,config=types.EmbedContentConfig(output_dimensionality=dimensions))
                return index,[item.values for item in response.embeddings]
            except Exception as exc:
                if attempt>=3 or not _transient(exc): raise
                time.sleep((1,2,4)[attempt])
    if not batches: return []
    workers=max(1,min(4,int(os.getenv('EMBED_MAX_WORKERS','4')),len(batches)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for index,values in pool.map(run,batches): results[index]=values
    return [vector for batch_values in results for vector in batch_values]

def extract_image_text(image_bytes, *, api_key, model, mime_type):
    part=types.Part.from_bytes(data=image_bytes,mime_type=mime_type)
    response=embedding_client(api_key).models.generate_content(model=model,contents=['Extract all readable educational text and describe relevant diagrams, tables, formulas and labels faithfully. Preserve structure. Do not guess unreadable content.',part])
    return response.text or ''
