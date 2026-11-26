import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def embed_texts(texts, *, base_url, model, timeout=120.0, batch=50, task='search_document'):
    if not texts:
        return []
    if batch <= 0:
        raise ValueError('Embedding batch size must be greater than zero.')

    vectors = []
    for start in range(0, len(texts), batch):
        batch_texts = [f'task: {task}\n{text}' for text in texts[start:start + batch]]
        request = Request(
            f'{base_url.rstrip("/")}/api/embed',
            data=json.dumps({'model': model, 'input': batch_texts}).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode('utf-8'))
        except HTTPError as exc:
            detail = exc.read().decode('utf-8', errors='replace')
            raise RuntimeError(f'Ollama embedding request failed (HTTP {exc.code}): {detail}') from exc
        except URLError as exc:
            raise RuntimeError(f'Could not connect to Ollama at {base_url}: {exc.reason}') from exc

        batch_vectors = payload.get('embeddings')
        if not isinstance(batch_vectors, list) or len(batch_vectors) != len(batch_texts):
            raise RuntimeError(
                f'Ollama returned {len(batch_vectors) if isinstance(batch_vectors, list) else 0} '
                f'embeddings for {len(batch_texts)} texts.'
            )
        vectors.extend(batch_vectors)
    return vectors


def embed_text(text, *, base_url, model, timeout=120.0):
    return embed_texts([text], base_url=base_url, model=model, timeout=timeout, task='search_query')[0]
