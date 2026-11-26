from unittest import TestCase
from unittest.mock import patch

from core.schemas.validation import SUPERVISOR_SCHEMA, UPLOAD_VALIDATION_SCHEMA

class LLMArchitectureTests(TestCase):
    def test_upload_schema_requires_teacher_approval(self):
        from jsonschema import validate, ValidationError
        valid = {
            'detected_subject': 'AI', 'detected_semester': 'Semester 5',
            'matched_topics': ['Agents'], 'mismatch_reasons': [],
            'confidence': 0.91, 'requires_teacher_approval': True,
            'summary': 'Relevant material.',
        }
        validate(valid, UPLOAD_VALIDATION_SCHEMA)
        valid['requires_teacher_approval'] = False
        with self.assertRaises(ValidationError):
            validate(valid, UPLOAD_VALIDATION_SCHEMA)

    def test_supervisor_schema_limits_worker_names(self):
        from jsonschema import validate, ValidationError
        valid = {'steps':[{'worker':'course_retrieval','action':'retrieve'}], 'clarification_required':False, 'clarification_question':'', 'reason':'Course question.'}
        validate(valid, SUPERVISOR_SCHEMA)
        valid['steps'][0]['action'] = 'publish_without_approval'
        with self.assertRaises(ValidationError):
            validate(valid, SUPERVISOR_SCHEMA)

    @patch('core.llm.factory.settings')
    def test_provider_factory_selects_gemini_or_anthropic(self, settings_mock):
        settings_mock.GEMINI_API_KEY = 'g-key'
        settings_mock.ANTHROPIC_API_KEY = 'a-key'
        settings_mock.LLM_REQUEST_TIMEOUT = 30
        with patch('core.llm.gemini.genai.Client') as gemini_client:
            from core.llm.factory import get_provider
            get_provider.cache_clear()
            provider = get_provider('gemini')
            self.assertEqual(provider.client, gemini_client.return_value)
        get_provider.cache_clear()
        with patch('core.llm.anthropic.Anthropic') as anthropic_client:
            provider = get_provider('anthropic')
            self.assertEqual(provider.client, anthropic_client.return_value)
        get_provider.cache_clear()

class GeminiEmbeddingConcurrencyTests(TestCase):
    def test_parallel_embedding_batches_preserve_input_order(self):
        from types import SimpleNamespace
        from core.llm import gemini
        class Models:
            def embed_content(self, *, model, contents, config):
                # Return a vector that identifies each input; simulated latency makes completion order differ.
                import time
                if contents and contents[0] == 'first': time.sleep(0.03)
                def value(text):
                    return -1.0 if text == 'first' else float(int(text.split('-')[1]))
                return SimpleNamespace(embeddings=[SimpleNamespace(values=[value(item)]) for item in contents])
        client=SimpleNamespace(models=Models())
        with patch('core.llm.gemini.embedding_client',return_value=client):
            result=gemini.embed_texts(['first'] + [f'item-{i}' for i in range(100)],api_key='k',model='m',dimensions=2,batch=50)
        self.assertEqual(len(result),101)
        self.assertEqual(result[0],[-1.0])
        self.assertEqual(result[50],[49.0])
