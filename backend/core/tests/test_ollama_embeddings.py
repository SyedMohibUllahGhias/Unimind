import io
import json
from unittest import TestCase
from unittest.mock import patch

from core.llm.ollama_embeddings import embed_text, embed_texts


class OllamaEmbeddingTests(TestCase):
    @patch('core.llm.ollama_embeddings.urlopen')
    def test_batch_uses_local_model_and_document_task(self, urlopen):
        urlopen.return_value = io.BytesIO(b'{"embeddings":[[0.1,0.2],[0.3,0.4]]}')

        vectors = embed_texts(
            ['first document', 'second document'],
            base_url='http://localhost:11434/',
            model='embeddinggemma:latest',
        )

        self.assertEqual(vectors, [[0.1, 0.2], [0.3, 0.4]])
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, 'http://localhost:11434/api/embed')
        self.assertEqual(json.loads(request.data), {
            'model': 'embeddinggemma:latest',
            'input': ['task: search_document\nfirst document', 'task: search_document\nsecond document'],
        })

    @patch('core.llm.ollama_embeddings.urlopen')
    def test_query_uses_search_query_task(self, urlopen):
        urlopen.return_value = io.BytesIO(b'{"embeddings":[[0.1,0.2]]}')

        self.assertEqual(
            embed_text('question', base_url='http://localhost:11434', model='embeddinggemma:latest'),
            [0.1, 0.2],
        )
        request = urlopen.call_args.args[0]
        self.assertEqual(json.loads(request.data)['input'], ['task: search_query\nquestion'])

    @patch('core.llm.ollama_embeddings.urlopen')
    def test_incomplete_ollama_response_is_an_error(self, urlopen):
        urlopen.return_value = io.BytesIO(b'{"embeddings":[]}')

        with self.assertRaisesRegex(RuntimeError, '0 embeddings for 1 texts'):
            embed_text('question', base_url='http://localhost:11434', model='embeddinggemma:latest')
