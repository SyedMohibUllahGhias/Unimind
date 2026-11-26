"""In-process, database-claimed asynchronous publishing."""
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from django.db import close_old_connections, transaction
from django.db.models import F
from django.utils import timezone, dateparse

from core.models import DriveConnection, DriveFile, DocumentChunk, FileSubmission
from core.services.drive import drive_service, publish_submission
from core.services.documents import chunks
from core.services.ai import embed_many
from core.services.timing import measure
from core.services.vector_store import cached_search
from core.models import DocumentChunk

logger = logging.getLogger('unimind.publish')
PUBLISH_POOL = ThreadPoolExecutor(max_workers=max(1, int(os.getenv('PUBLISH_MAX_WORKERS', '2'))))
TRANSIENT_MARKERS = ('429', '500', '502', '503', '504', 'timeout', 'timed out', 'temporarily unavailable')
PUBLISH_TIMING_STEPS = ('drive_auth', 'drive_folder', 'drive_upload', 'chunking', 'embedding', 'db_write')


def _transient(exc):
    code = getattr(exc, 'status_code', None) or getattr(exc, 'code', None)
    message = str(exc).lower()
    return code in (429, 500, 502, 503, 504) or any(marker in message for marker in TRANSIENT_MARKERS)


def enqueue_publish(submission_id):
    PUBLISH_POOL.submit(publish_submission_job, submission_id)


def _thread_task(function, *args):
    close_old_connections()
    try:
        return function(*args)
    finally:
        close_old_connections()


class _DriveRetriesExhausted(Exception):
    pass


def _upload(submission, connection, timings):
    with measure(timings, 'drive_auth'):
        service = drive_service(connection)  # one service per job; only this thread uses it
    last_error = None
    for attempt in range(4):
        try:
            with measure(timings, 'drive_upload'):
                created = publish_submission(connection, submission, service=service, timings=timings)
            FileSubmission.objects.filter(pk=submission.pk).update(drive_file_id=created['id'])
            return created
        except Exception as exc:
            last_error = exc
            if attempt >= 3 or not _transient(exc):
                break
            time.sleep((1, 2, 4)[attempt])
    raise _DriveRetriesExhausted(f'Drive upload failed after retries: {last_error}') from last_error


def _embed(submission, timings):
    with measure(timings, 'chunking'):
        parts = chunks(submission.extracted_text)
    with measure(timings, 'embedding'):
        vectors = embed_many(parts)
    return parts, vectors


def _warm_scope(semester_id, subject_id, dimension):
    try:
        base = DocumentChunk.objects.filter(file__semester_id=semester_id, file__subject_id=subject_id, embedding__isnull=False)
        aggregate = base.aggregate(n=__import__('django.db.models', fromlist=['Count']).Count('id'), m=__import__('django.db.models', fromlist=['Max']).Max('id'))
        if aggregate['n']:
            cached_search([0.0] * dimension, lambda: list(base.select_related('file')), scope=f'docs-{semester_id}-{subject_id}', version=(aggregate['n'], aggregate['m']), limit=1)
    except Exception:
        logger.exception('Could not warm FAISS scope semester=%s subject=%s', semester_id, subject_id)


def publish_submission_job(submission_id):
    close_old_connections()
    try:
        claimed = FileSubmission.objects.filter(pk=submission_id, status='approved', publish_status__in=['queued', 'failed']).update(
            publish_status='publishing', publish_error='', publish_queued_at=timezone.now(), publish_attempts=F('publish_attempts') + 1)
        if not claimed:
            return
        submission = FileSubmission.objects.select_related('subject', 'semester').get(pk=submission_id)
        timings = dict(submission.publish_timings or {})
        for step in PUBLISH_TIMING_STEPS:
            timings.pop(step, None)
        connection = DriveConnection.objects.order_by('-updated_at').first()
        if not connection:
            raise RuntimeError('Google Drive connection is missing.')

        last_error = None
        for attempt in range(4):
            try:
                with ThreadPoolExecutor(max_workers=2) as pair:
                    upload_future = None
                    if not submission.drive_file_id:
                        upload_future = pair.submit(_thread_task, _upload, submission, connection, timings)
                    embed_future = pair.submit(_thread_task, _embed, submission, timings)
                    created = upload_future.result() if upload_future else None
                    parts, vectors = embed_future.result()
                if created:
                    drive_id = created['id']
                    meta = created
                else:
                    drive_id = submission.drive_file_id
                    meta = {'id': drive_id, 'name': submission.original_name}
                db_started = time.perf_counter()
                with transaction.atomic():
                    item, _ = DriveFile.objects.update_or_create(drive_id=drive_id, defaults={
                        'name': meta.get('name') or submission.original_name,
                        'mime_type': meta.get('mimeType', ''), 'semester': submission.semester,
                        'subject': submission.subject, 'web_view_link': meta.get('webViewLink', ''),
                        'modified_time': dateparse.parse_datetime(meta.get('modifiedTime', '') or ''),
                        'extracted_text': submission.extracted_text,
                    })
                    item.chunks.all().delete()
                    DocumentChunk.objects.bulk_create([
                        DocumentChunk(file=item, text=part, chunk_index=i, embedding=vector)
                        for i, (part, vector) in enumerate(zip(parts, vectors))
                    ])
                    if 'outline' in submission.original_name.lower():
                        submission.subject.outline_text = submission.extracted_text
                        submission.subject.save(update_fields=['outline_text'])
                    timings['db_write'] = round((time.perf_counter() - db_started) * 1000, 2)
                    FileSubmission.objects.filter(pk=submission_id).update(publish_status='published', publish_error='', published_at=timezone.now(), publish_timings=timings)
                logger.info('publish_timing step=db_write duration_ms=%s', timings['db_write'])
                _warm_scope(submission.semester_id, submission.subject_id, len(vectors[0]) if vectors else 768)
                logger.info('publish_complete submission_id=%s timings=%s', submission_id, timings)
                return
            except Exception as exc:
                last_error = exc
                if attempt >= 3 or not _transient(exc):
                    break
                time.sleep((1, 2, 4)[attempt])
                submission.refresh_from_db(fields=['drive_file_id'])
        FileSubmission.objects.filter(pk=submission_id).update(
            publish_status='failed', publish_error=str(last_error)[:4000], publish_timings=timings)
        logger.error('publish_failed submission_id=%s error=%s timings=%s', submission_id, last_error, timings)
    except Exception as exc:
        FileSubmission.objects.filter(pk=submission_id).update(publish_status='failed', publish_error=str(exc)[:4000])
        logger.exception('publish_worker_error submission_id=%s', submission_id)
    finally:
        close_old_connections()


def requeue_stale_submissions():
    cutoff = timezone.now() - timedelta(minutes=5)
    with transaction.atomic():
        qs = FileSubmission.objects.select_for_update().filter(
            status='approved', publish_status__in=['queued', 'publishing'], publish_queued_at__lt=cutoff)
        ids = list(qs.values_list('pk', flat=True))
        if ids:
            FileSubmission.objects.filter(pk__in=ids, status='approved',
                publish_status__in=['queued', 'publishing'], publish_queued_at__lt=cutoff).update(
                    publish_status='queued', publish_error='', publish_queued_at=timezone.now())
    for submission_id in ids:
        enqueue_publish(submission_id)
    return len(ids)
