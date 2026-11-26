from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from core.services import ai

class AiProviderBoundaryTests(TestCase):
    @patch('core.llm.ollama_embeddings.embed_text',return_value=[.1,.2])
    def test_embeddings_use_local_ollama_model(self, embed_text):
        self.assertEqual(ai.embed('question'),[.1,.2])
        embed_text.assert_called_once()
        self.assertEqual(embed_text.call_args.kwargs['model'],'embeddinggemma:latest')
        self.assertEqual(embed_text.call_args.kwargs['base_url'],'http://localhost:11434')

    @patch('core.llm.factory.generate_text',return_value='grounded answer')
    def test_answer_uses_single_prompt_from_prompts_file(self, generate_text):
        user=SimpleNamespace(role='student',semester=None)
        self.assertEqual(ai.answer(user,'question',history='history',context='Source: lecture.pdf\\nEvidence'), 'grounded answer')
        args=generate_text.call_args.kwargs
        self.assertIn('cite source file names',args['system'].lower())
        self.assertNotIn('You are UniMind',args['prompt'])
        self.assertIn('lecture.pdf',args['prompt'])
