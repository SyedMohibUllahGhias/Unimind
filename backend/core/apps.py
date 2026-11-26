from django.apps import AppConfig

_PUBLISH_RECOVERY_STARTED = False

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Seed Semester 1–8 and the complete subject catalog after migrations.
        from django.db.models.signals import post_migrate
        from .signals import seed_default_semesters
        post_migrate.connect(seed_default_semesters, sender=self, dispatch_uid='core.seed_semesters')
        import os, sys
        if os.environ.get('RUN_MAIN') == 'false' or ('runserver' in sys.argv and os.environ.get('RUN_MAIN') != 'true') or any(command in sys.argv for command in ('migrate','makemigrations','test','check','publish_pending','reembed_vectors')):
            return
        global _PUBLISH_RECOVERY_STARTED
        if _PUBLISH_RECOVERY_STARTED:
            return
        _PUBLISH_RECOVERY_STARTED = True
        try:
            from .services.publisher import requeue_stale_submissions
            requeue_stale_submissions()
        except Exception:
            import logging
            logging.getLogger('unimind.publish').exception('Startup publish recovery skipped; run manage.py publish_pending after migrations.')
