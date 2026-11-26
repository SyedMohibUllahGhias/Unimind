import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from django.conf import settings

if not settings.configured:
    settings.configure(FAISS_INDEX_DIR=Path(tempfile.gettempdir()) / 'student-helper-faiss-tests')

from core.services.vector_store import _MEM, cached_search, search


class FaissVectorStoreTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.settings_patch = patch(
            'core.services.vector_store.settings.FAISS_INDEX_DIR',
            Path(self.directory.name),
        )
        self.settings_patch.start()

    def tearDown(self):
        _MEM.clear()
        self.settings_patch.stop()
        self.directory.cleanup()

    def test_search_returns_cosine_similarity_order_and_persists_index(self):
        records = [
            SimpleNamespace(pk=1, embedding=[0.0, 1.0]),
            SimpleNamespace(pk=2, embedding=[0.8, 0.6]),
        ]

        results = search([1.0, 0.0], records, scope='test-scope', limit=2)

        self.assertEqual([record.pk for record, _ in results], [2, 1])
        self.assertAlmostEqual(results[0][1], 0.8, places=6)
        self.assertEqual(len(list(Path(self.directory.name).glob('*.faiss'))), 1)

        search([1.0, 0.0], records, scope='test-scope', limit=2)
        self.assertEqual(len(list(Path(self.directory.name).glob('*.faiss'))), 1)

    def test_search_rejects_mismatched_embedding_dimensions(self):
        records = [SimpleNamespace(pk=1, embedding=[1.0])]

        with self.assertRaisesRegex(ValueError, 'expected 2'):
            search([1.0, 0.0], records, scope='test-scope', limit=1)

    def test_cached_search_persists_faiss_index_locally(self):
        records = [
            SimpleNamespace(pk=1, embedding=[0.0, 1.0]),
            SimpleNamespace(pk=2, embedding=[1.0, 0.0]),
        ]

        results = cached_search(
            [1.0, 0.0],
            lambda: records,
            scope='cached-test-scope',
            version=(2, 2),
            limit=1,
        )

        self.assertEqual(results[0][0].pk, 2)
        self.assertEqual(len(list(Path(self.directory.name).glob('*.faiss'))), 1)
