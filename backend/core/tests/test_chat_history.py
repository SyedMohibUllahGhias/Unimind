from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from core.models import ChatSession, Semester


class ChatHistoryDeletionTests(APITestCase):
    def setUp(self):
        semester = Semester.objects.get(order=1)
        self.user = get_user_model().objects.create_user(
            username='history-user',
            password='test-password',
            semester=semester,
        )
        self.other_user = get_user_model().objects.create_user(
            username='other-history-user',
            password='test-password',
            semester=semester,
        )
        self.chat = ChatSession.objects.create(user=self.user, semester=semester, title='My chat')
        self.other_chat = ChatSession.objects.create(user=self.other_user, semester=semester, title='Other chat')
        self.client.force_authenticate(self.user)

    def test_delete_one_chat(self):
        response = self.client.delete(f'/api/chats/{self.chat.pk}/messages/')

        self.assertEqual(response.status_code, 200)
        self.assertFalse(ChatSession.objects.filter(pk=self.chat.pk).exists())
        self.assertTrue(ChatSession.objects.filter(pk=self.other_chat.pk).exists())

    def test_delete_all_chats_only_for_current_user(self):
        response = self.client.delete('/api/chats/')

        self.assertEqual(response.status_code, 200)
        self.assertFalse(ChatSession.objects.filter(user=self.user).exists())
        self.assertTrue(ChatSession.objects.filter(user=self.other_user).exists())
