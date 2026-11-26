from unittest import TestCase
from unittest.mock import patch
from django.test import TestCase as DjangoTestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from django.core.files.uploadedfile import SimpleUploadedFile
from core.models import Semester, Subject, User, DriveFile, DocumentChunk, FileSubmission
from core.services.ai import retrieve_drive, LIMITATION_RESPONSE
from core.views import ChatAskView

class RetrievalScopeTests(DjangoTestCase):
    def setUp(self):
        self.s1=Semester.objects.get_or_create(name='Semester 1',defaults={'order':1})[0]
        self.s2=Semester.objects.get_or_create(name='Semester 2',defaults={'order':2})[0]
        self.bio=Subject.objects.create(name='Biology',semester=self.s1)
        self.cs=Subject.objects.create(name='Computer Science',semester=self.s1)
        self.other=Subject.objects.create(name='Biology',semester=self.s2)
        self.user=User.objects.create_user(username='retrieval-student',password='safe-password',semester=self.s1)
        self.file_bio=DriveFile.objects.create(drive_id='bio',name='biology.pdf',semester=self.s1,subject=self.bio)
        self.file_cs=DriveFile.objects.create(drive_id='cs',name='cs.pdf',semester=self.s1,subject=self.cs)
        self.file_other=DriveFile.objects.create(drive_id='other',name='other.pdf',semester=self.s2,subject=self.other)
        for f in [self.file_bio,self.file_cs,self.file_other]: DocumentChunk.objects.create(file=f,text='approved text',embedding=[.1,.2])

    @patch('core.services.ai.cached_search')
    def test_retrieval_filters_by_semester_and_subject(self, search):
        search.side_effect=lambda vector,loader,**kwargs:[(row,.99) for row in loader()]
        context,sources=retrieve_drive(self.user,[.1,.2],subject=self.bio)
        self.assertIn('biology.pdf',context)
        self.assertNotIn('cs.pdf',context)
        self.assertNotIn('other.pdf',context)
        self.assertEqual([item['id'] for item in sources],[self.file_bio.pk])

    @patch('core.services.ai.cached_search')
    def test_pending_and_rejected_submissions_are_not_retrieved(self, search):
        teacher=User.objects.create_user(username='upload-owner',password='safe-password',role='teacher',semester=self.s1)
        for status in ('pending','rejected'):
            FileSubmission.objects.create(uploaded_by=teacher,file=SimpleUploadedFile(status+'.txt',b'not approved'),original_name=status+'.txt',semester=self.s1,subject=self.bio,extracted_text='not approved',status=status)
        search.side_effect=lambda vector,loader,**kwargs:[(row,.99) for row in loader()]
        context,sources=retrieve_drive(self.user,[.1,.2],subject=self.bio)
        self.assertNotIn('not approved',context)
        self.assertNotIn('pending.txt',[item['name'] for item in sources])
        self.assertNotIn('rejected.txt',[item['name'] for item in sources])

    @patch('core.services.ai.cached_search',return_value=[])
    def test_no_relevant_passages_returns_empty_context(self, search):
        context,sources=retrieve_drive(self.user,[.1,.2],subject=self.bio)
        self.assertEqual(context,''); self.assertEqual(sources,[])

    @patch('core.services.ai.cached_search',return_value=[])
    def test_official_outline_is_used_when_no_document_chunks_match(self, search):
        self.bio.outline_text='GE-161\nCourse outcomes\nBasic composition'
        self.bio.save(update_fields=['outline_text'])
        context,sources=retrieve_drive(self.user,[.1,.2],subject=self.bio)
        self.assertIn('GE-161',context)
        self.assertIn('Official Course Outline',context)
        self.assertEqual(sources,[{'name':'Biology - Official Course Outline','outline':True}])

class ChatGroundingViewTests(DjangoTestCase):
    def setUp(self):
        self.sem=Semester.objects.get_or_create(name='Semester 1',defaults={'order':1})[0]
        self.subject=Subject.objects.create(name='Biology',semester=self.sem)
        self.student=User.objects.create_user(username='chat-student',password='safe-password',semester=self.sem)
        self.factory=APIRequestFactory()

    @patch('core.views.answer',side_effect=AssertionError('LLM must not be called for unsupported course facts'))
    @patch('core.views.orchestrator.retrieve',return_value=('',[]))
    @patch('core.views.retrieve_history',return_value=None)
    @patch('core.views.exact_history',return_value=None)
    @patch('core.views.embed',return_value=[.1,.2])
    @patch.object(__import__('core.views',fromlist=['orchestrator']).orchestrator,'route_chat',return_value={'steps':[{'worker':'course_retrieval','action':'retrieve'},{'worker':'course_retrieval','action':'answer'}],'clarification_required':False,'clarification_question':'','reason':'question'})
    def test_limitation_response_without_llm(self, route, embed, exact, history, retrieve, answer_mock):
        request=self.factory.post('/api/chat/ask/',{'message':'Explain the cell membrane','subject_id':self.subject.pk},format='json')
        force_authenticate(request,user=self.student)
        response=ChatAskView.as_view()(request)
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data['message']['content'],LIMITATION_RESPONSE)
        self.assertEqual(response.data['retrieval_mode'],'limitation')
        answer_mock.assert_not_called()
