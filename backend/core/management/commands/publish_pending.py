from django.core.management.base import BaseCommand
from core.services.publisher import requeue_stale_submissions

class Command(BaseCommand):
    help = 'Requeue approved publishing jobs stuck in queued/publishing for more than five minutes.'
    def handle(self, *args, **options):
        count=requeue_stale_submissions()
        self.stdout.write(self.style.SUCCESS(f'Requeued {count} stale publishing job(s).'))
