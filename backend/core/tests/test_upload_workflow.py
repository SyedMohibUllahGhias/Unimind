import tempfile
from unittest.mock import patch
from django.test import TestCase, override_settings
from rest_framework.test import APIRequestFactory, force_authenticate
from django.core.files.uploadedfile import SimpleUploadedFile
from core.models import Semester, Subject, User, FileSubmission, DriveConnection, DriveFile, DocumentChunk
from core.views import TeacherUploadView, SubmissionReviewView, ChatAskView

@override_settings(MEDIA_ROOT=tempfile.gettempdir() + '/unimind-test-media')
class UploadApprovalGateTests(TestCase):
    def setUp(self):
        self.sem=Semester.objects.get_or_create(
            name='Semester 1',
            defaults={'order': 1},
        )[0]
        self.subject=Subject.objects.create(name='Biology',semester=self.sem)
        self.teacher=User.objects.create_user(username='teacher-upload',password='safe-password',role='teacher',semester=self.sem)
        self.factory=APIRequestFactory()
        self.report={'detected_subject':'Biology','detected_semester':'Semester 1','matched_topics':['Cells'],'mismatch_reasons':[],'confidence':.9,'requires_teacher_approval':True,'summary':'Matches.'}

    def upload(self, payload=b'biology lecture'):
        request=self.factory.post('/api/files/upload/',{'subject':self.subject.pk,'file':SimpleUploadedFile('lecture.txt',payload,content_type='text/plain')},format='multipart')
        force_authenticate(request,user=self.teacher)
        return TeacherUploadView.as_view()(request)

    @patch('core.views.extract_text',return_value='Biology Semester 1 cells')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'route_chat',return_value={'steps':[{'worker':'upload_validation','action':'validate'},{'worker':'upload_validation','action':'request_approval'}],'clarification_required':False,'clarification_question':'','reason':'upload'})
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'validate_document')
    def test_upload_creates_pending_without_index_or_drive(self, validate, route, extract):
        validate.return_value=self.report
        response=self.upload()
        self.assertEqual(response.status_code,201)
        submission=FileSubmission.objects.get()
        self.assertEqual(submission.status,'pending')
        self.assertEqual(DocumentChunk.objects.count(),0)
        self.assertEqual(DriveConnection.objects.count(),0)

    @patch('core.views.extract_text',return_value='Biology Semester 1 cells')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'route_chat',return_value={'steps':[{'worker':'upload_validation','action':'validate'}],'clarification_required':False,'clarification_question':'','reason':'upload'})
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'validate_document')
    def test_exact_duplicate_returns_409(self, validate, route, extract):
        validate.return_value=self.report
        self.assertEqual(self.upload().status_code,201)
        self.assertEqual(self.upload().status_code,409)
        self.assertEqual(extract.call_count,1)

    def test_approve_is_the_only_publish_and_index_path(self):
        submission=FileSubmission.objects.create(uploaded_by=self.teacher,file=SimpleUploadedFile('lecture.txt',b'cells'),original_name='lecture.txt',semester=self.sem,subject=self.subject,extracted_text='cells',verification=self.report,sha256='a'*64)
        connection=DriveConnection.objects.create(access_token='access-token',refresh_token='refresh-token')
        request=self.factory.post('/api/submissions/%s/review/'%submission.pk,{'decision':'approve'},format='json')
        force_authenticate(request,user=self.teacher)
        with self.captureOnCommitCallbacks(execute=True):
            with patch('core.services.publisher.enqueue_publish') as enqueue, patch('core.services.publisher.publish_submission') as drive_upload, patch('core.services.publisher.drive_service') as drive_auth, patch('core.services.publisher.embed_many') as embedding:
                response=SubmissionReviewView.as_view()(request,submission_id=submission.pk)
                self.assertEqual(response.status_code,202)
                enqueue.assert_called_once_with(submission.pk)
                embedding.assert_not_called()
                drive_upload.assert_not_called()
                drive_auth.assert_not_called()
        submission.refresh_from_db(); self.assertEqual(submission.status,'approved'); self.assertEqual(submission.publish_status,'queued')


    @patch('core.views.extract_text',return_value='Biology Semester 1 cells')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'route_chat')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'validate_document')
    def test_upload_approval_then_grounded_question(self, validate, route, extract):
        route.return_value={'steps':[{'worker':'upload_validation','action':'validate'},{'worker':'upload_validation','action':'request_approval'}],'clarification_required':False,'clarification_question':'','reason':'upload'}
        validate.return_value=self.report
        uploaded=self.upload()
        self.assertEqual(uploaded.status_code,201)
        submission=FileSubmission.objects.get()
        connection=DriveConnection.objects.create(access_token='access-token')
        def mock_publish(conn, sub):
            file=DriveFile.objects.create(drive_id='published-drive-id',name='lecture.pdf',semester=self.sem,subject=self.subject)
            DocumentChunk.objects.create(file=file,text='Cell membranes regulate transport.',embedding=[.1,.2])
            return {'drive_id':file.drive_id,'name':file.name}
        from core.models import DriveFile
        approve=self.factory.post('/api/submissions/%s/review/'%submission.pk,{'decision':'approve'},format='json')
        force_authenticate(approve,user=self.teacher)
        with self.captureOnCommitCallbacks(execute=True):
            with patch('core.services.publisher.enqueue_publish') as enqueue:
                approved=SubmissionReviewView.as_view()(approve,submission_id=submission.pk)
                self.assertEqual(approved.status_code,202)
                enqueue.assert_called_once_with(submission.pk)
        mock_publish(connection,submission)
        student=User.objects.create_user(username='e2e-student',password='safe-password',role='student',semester=self.sem)
        route.return_value={'steps':[{'worker':'course_retrieval','action':'retrieve'},{'worker':'course_retrieval','action':'answer'}],'clarification_required':False,'clarification_question':'','reason':'question'}
        ask=self.factory.post('/api/chat/ask/',{'message':'Explain cell membranes','subject_id':self.subject.pk},format='json')
        force_authenticate(ask,user=student)
        with patch('core.views.embed',return_value=[.1,.2]), patch('core.views.exact_history',return_value=None), patch('core.views.retrieve_history',return_value=None), patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'retrieve',return_value=('Source: lecture.pdf\nCell membranes regulate transport.',[{'id':1,'name':'lecture.pdf','url':''}])), patch('core.views.answer',return_value='Cell membranes regulate transport (lecture.pdf).'):
            response=ChatAskView.as_view()(ask)
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data['source_names'],['lecture.pdf'])
        self.assertEqual(response.data['source_ids'],[1])

    @patch('core.views.extract_text',return_value='Biology Semester 1 cells')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'route_chat')
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'validate_document')
    def test_upload_uses_deterministic_plan_without_supervisor_llm(self, validate, route, extract):
        validate.return_value=self.report
        response=self.upload()
        self.assertEqual(response.status_code,201)
        route.assert_not_called()
        self.assertEqual(response.data['supervisor_plan'][0]['action'],'validate')
        from core.models import AgentTrace
        trace=AgentTrace.objects.get(agent='supervisor')
        self.assertEqual(trace.tool_calls,['deterministic_upload_plan'])

    def test_retry_endpoint_requeues_only_approved_failed_submissions(self):
        from core.views import RetryPublishView
        submission=FileSubmission.objects.create(uploaded_by=self.teacher,file=SimpleUploadedFile('lecture.txt',b'cells'),original_name='lecture.txt',semester=self.sem,subject=self.subject,status='approved',publish_status='failed')
        DriveConnection.objects.create(access_token='access-token')
        request=self.factory.post('/api/submissions/%s/retry-publish/'%submission.pk,{},format='json')
        force_authenticate(request,user=self.teacher)
        with self.captureOnCommitCallbacks(execute=True):
            with patch('core.services.publisher.enqueue_publish') as enqueue:
                response=RetryPublishView.as_view()(request,submission_id=submission.pk)
                self.assertEqual(response.status_code,202)
                enqueue.assert_called_once_with(submission.pk)
        submission.refresh_from_db(); self.assertEqual(submission.publish_status,'queued')

    def test_reject_never_publishes_or_indexes(self):
        submission=FileSubmission.objects.create(uploaded_by=self.teacher,file=SimpleUploadedFile('lecture.txt',b'cells'),original_name='lecture.txt',semester=self.sem,subject=self.subject,extracted_text='cells',verification=self.report,sha256='b'*64)
        request=self.factory.post('/api/submissions/%s/review/'%submission.pk,{'decision':'reject'},format='json')
        force_authenticate(request,user=self.teacher)
        response=SubmissionReviewView.as_view()(request,submission_id=submission.pk)
        self.assertEqual(response.status_code,200)
        submission.refresh_from_db(); self.assertEqual(submission.status,'rejected')
        self.assertEqual(DocumentChunk.objects.count(),0)
