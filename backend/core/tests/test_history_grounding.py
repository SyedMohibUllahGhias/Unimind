from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from core.models import Semester, Subject, User, ChatSession, ChatMessage, DriveFile
from core.services.ai import exact_history, retrieve_history, LIMITATION_RESPONSE
from unittest.mock import patch

class HistoryIsolationTests(TestCase):
    def setUp(self):
        self.semester=Semester.objects.create(name='Semester 1',order=1)
        self.bio=Subject.objects.create(name='Biology',semester=self.semester)
        self.cs=Subject.objects.create(name='Computer Science',semester=self.semester)
        self.user=User.objects.create_user(username='history-user',password='safe-password',semester=self.semester)

    def add_exchange(self, subject, answer_text='Grounded answer'):
        session=ChatSession.objects.create(user=self.user,semester=self.semester)
        user_message=ChatMessage.objects.create(session=session,role='user',content='Explain the cell membrane structure',sources=[{'subject_id':subject.pk}])
        if answer_text!=LIMITATION_RESPONSE:
            source=DriveFile.objects.create(drive_id=f'source-{subject.pk}',name='lecture.pdf',semester=self.semester,subject=subject)
            sources=[{'id':source.pk,'name':'lecture.pdf'}]
        else: sources=[{'subject_id':subject.pk,'limitation':True}]
        ChatMessage.objects.create(session=session,role='assistant',content=answer_text,sources=sources)
        return user_message

    def test_exact_history_does_not_leak_between_subjects(self):
        self.add_exchange(self.bio)
        self.assertIsNone(exact_history(self.user,'Explain the cell membrane structure',self.semester.pk,self.cs.pk))
        self.assertEqual(exact_history(self.user,'Explain the cell membrane structure',self.semester.pk,self.bio.pk)[0],'Grounded answer')

    @patch('core.services.ai.cached_search')
    def test_vector_history_retrieval_is_subject_scoped(self, search):
        user_message=self.add_exchange(self.bio)
        ChatMessage.objects.filter(pk=user_message.pk).update(embedding=[0.1,0.2])
        search.side_effect=lambda vector,loader,**kwargs: ([(rows[0],.99)] if (rows:=loader()) else [])
        result=retrieve_history(self.user,[0.1,0.2],self.semester.pk,self.cs.pk)
        self.assertIsNone(result)
        self.assertIn(f'-{self.cs.pk}',search.call_args.kwargs['scope'])

    def test_new_approved_drive_file_invalidates_cached_answer(self):
        user_message=self.add_exchange(self.bio)
        old=timezone.now()-timedelta(days=2)
        ChatMessage.objects.filter(pk=user_message.pk).update(created_at=old)
        ChatMessage.objects.filter(session=user_message.session,role='assistant').update(created_at=old+timedelta(seconds=1))
        DriveFile.objects.create(drive_id='new-approved-file',name='new-lecture.pdf',semester=self.semester,subject=self.bio)
        self.assertIsNone(exact_history(self.user,'Explain the cell membrane structure',self.semester.pk,self.bio.pk))

    def test_limitation_response_can_be_reused_for_same_subject(self):
        self.add_exchange(self.bio,LIMITATION_RESPONSE)
        result=exact_history(self.user,'Explain the cell membrane structure',self.semester.pk,self.bio.pk)
        self.assertEqual(result[0],LIMITATION_RESPONSE)
