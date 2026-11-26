from django.core.management.base import BaseCommand

from core.models import ChatMessage, DocumentChunk
from core.services.ai import embed_many


class Command(BaseCommand):
    help = 'Re-embed stored document chunks and user chat messages with the configured local model.'

    def add_arguments(self, parser):
        parser.add_argument('--batch-size', type=int, default=50)

    def handle(self, *args, **options):
        batch_size = options['batch_size']
        if batch_size <= 0:
            raise ValueError('--batch-size must be greater than zero.')

        chunks_count = self._reembed(
            DocumentChunk.objects.all(),
            text_field='text',
            task='search_document',
            batch_size=batch_size,
        )
        messages_count = self._reembed(
            ChatMessage.objects.filter(role='user'),
            text_field='content',
            task='search_query',
            batch_size=batch_size,
        )
        self.stdout.write(self.style.SUCCESS(
            f'Re-embedded {chunks_count} document chunk(s) and {messages_count} chat message(s). '
            'Restart the backend to clear in-memory FAISS caches.'
        ))

    def _reembed(self, queryset, *, text_field, task, batch_size):
        count = 0
        last_pk = 0
        while True:
            rows = list(queryset.filter(pk__gt=last_pk).order_by('pk')[:batch_size])
            if not rows:
                return count
            vectors = embed_many(
                [getattr(row, text_field) for row in rows],
                batch=batch_size,
                task=task,
            )
            if len(vectors) != len(rows):
                raise RuntimeError(f'Expected {len(rows)} vectors, received {len(vectors)}.')
            for row, vector in zip(rows, vectors):
                row.embedding = vector
            queryset.model.objects.bulk_update(rows, ['embedding'], batch_size=batch_size)
            count += len(rows)
            last_pk = rows[-1].pk
