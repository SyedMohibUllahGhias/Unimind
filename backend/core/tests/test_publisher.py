import tempfile
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TransactionTestCase, override_settings
from core.models import Semester, Subject, User, FileSubmission, DriveConnection, DriveFile, DocumentChunk
from core.services.publisher import publish_submission_job

@override_settings(MEDIA_ROOT=tempfile.gettempdir() + '/unimind-publisher-tests')
class PublisherTests(TransactionTestCase):
    def setUp(self):
        self.sem=Semester.objects.get_or_create(name='Publisher Semester',defaults={'order':81})[0]
        self.subject=Subject.objects.create(name='Publisher Biology',semester=self.sem)
        self.teacher=User.objects.create_user(username='publisher-teacher',password='password',role='teacher',semester=self.sem)
        DriveConnection.objects.create(access_token='access')

    def submission(self, **kwargs):
        defaults=dict(uploaded_by=self.teacher,file=SimpleUploadedFile('lecture.txt',b'cell biology'),original_name='lecture.txt',semester=self.sem,subject=self.subject,extracted_text='cell biology',status='approved',publish_status='queued')
        defaults.update(kwargs)
        return FileSubmission.objects.create(**defaults)

    @patch('core.services.publisher._warm_scope')
    @patch('core.services.publisher.embed_many',return_value=[[0.1,0.2]])
    @patch('core.services.publisher.publish_submission',return_value={'id':'drive-success','name':'lecture.txt','mimeType':'text/plain','webViewLink':'https://drive.test/file'})
    @patch('core.services.publisher.drive_service')
    def test_success_creates_drive_file_chunks_and_published_state(self, drive_service, upload, embed, warm):
        sub=self.submission(publish_timings={'validation_llm':100,'embedding':500000})
        publish_submission_job(sub.pk)
        sub.refresh_from_db()
        self.assertEqual(sub.publish_status,'published')
        self.assertEqual(sub.drive_file_id,'drive-success')
        self.assertEqual(sub.publish_timings['validation_llm'],100)
        self.assertLess(sub.publish_timings['embedding'],500000)
        self.assertTrue(DriveFile.objects.filter(drive_id='drive-success').exists())
        self.assertEqual(DocumentChunk.objects.filter(file__drive_id='drive-success').count(),1)
        upload.assert_called_once()

    @patch('core.services.publisher._warm_scope')
    @patch('core.services.publisher.drive_service')
    @patch('core.services.publisher.publish_submission')
    @patch('core.services.publisher.embed_many',side_effect=[RuntimeError('embedding failed'),[[0.1,0.2]]])
    def test_retry_after_upload_does_not_upload_twice(self, embed, upload, drive_service, warm):
        sub=self.submission()
        upload.return_value={'id':'drive-once','name':'lecture.txt'}
        publish_submission_job(sub.pk)
        sub.refresh_from_db()
        self.assertEqual(sub.publish_status,'failed')
        self.assertEqual(sub.drive_file_id,'drive-once')
        publish_submission_job(sub.pk)
        sub.refresh_from_db()
        self.assertEqual(sub.publish_status,'published')
        upload.assert_called_once()

    @patch('core.services.publisher.publish_submission')
    @patch('core.services.publisher.embed_many',side_effect=RuntimeError('permanent embedding failure'))
    @patch('core.services.publisher.drive_service')
    def test_failure_keeps_approval_and_marks_publish_failed(self, drive_service, embed, upload):
        sub=self.submission()
        upload.return_value={'id':'drive-failed','name':'lecture.txt'}
        publish_submission_job(sub.pk)
        sub.refresh_from_db()
        self.assertEqual(sub.status,'approved')
        self.assertEqual(sub.publish_status,'failed')
        self.assertIn('embedding',sub.publish_error)
        upload.assert_called_once()

    @patch('core.services.publisher._warm_scope')
    @patch('core.services.publisher.embed_many',return_value=[[0.1,0.2]])
    @patch('core.services.publisher.publish_submission',return_value={'id':'drive-double','name':'lecture.txt'})
    @patch('core.services.publisher.drive_service')
    def test_double_claim_only_publishes_once(self, drive_service, upload, embed, warm):
        sub=self.submission()
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(publish_submission_job,[sub.pk,sub.pk]))
        upload.assert_called_once()

    def test_pending_submission_cannot_be_claimed_or_indexed(self):
        sub=self.submission(status='pending')
        with patch('core.services.publisher.publish_submission') as upload:
            publish_submission_job(sub.pk)
        upload.assert_not_called()
        self.assertEqual(DocumentChunk.objects.count(),0)
        from core.services.ai import retrieve_drive
        context, sources = retrieve_drive(self.teacher, [0.1, 0.2], subject=self.subject)
        self.assertEqual(context, '')
        self.assertEqual(sources, [])
