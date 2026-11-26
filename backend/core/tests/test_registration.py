from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

from core.models import Semester
from core.serializers import RegisterSerializer


class RegisterSerializerTests(TestCase):
    def setUp(self):
        self.semester = Semester.objects.get(order=1)

    def test_student_registration_requires_and_saves_semester(self):
        serializer = RegisterSerializer(data={
            'username': 'student',
            'password': 'a-long-test-password',
            'role': 'student',
            'semester': self.semester.pk,
        })

        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertEqual(user.semester, self.semester)

    def test_student_registration_requires_semester(self):
        serializer = RegisterSerializer(data={
            'username': 'student',
            'password': 'a-long-test-password',
            'role': 'student',
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn('semester', serializer.errors)

    def test_username_may_contain_spaces_and_email_is_validated(self):
        serializer = RegisterSerializer(data={
            'username': 'Syed Mahad',
            'email': 'syedmahad@example.com',
            'password': 'a-long-test-password',
            'role': 'student',
            'semester': self.semester.pk,
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

        serializer = RegisterSerializer(data={
            'username': 'Syed Mahad',
            'email': 'not-a-valid-email',
            'password': 'a-long-test-password',
            'role': 'student',
            'semester': self.semester.pk,
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)

    @override_settings(TEACHER_REGISTRATION_KEY='test-teacher-key')
    def test_teacher_registration_requires_key_and_does_not_assign_semester(self):
        serializer = RegisterSerializer(data={
            'username': 'teacher',
            'password': 'a-long-test-password',
            'role': 'teacher',
            'semester': self.semester.pk,
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn('teacher_key', serializer.errors)

        serializer = RegisterSerializer(data={
            'username': 'teacher',
            'password': 'a-long-test-password',
            'role': 'teacher',
            'semester': self.semester.pk,
            'teacher_key': 'test-teacher-key',
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertIsNone(user.semester)
        self.assertFalse(hasattr(user, 'teacher_key'))


class ProfileUpdateTests(APITestCase):
    def setUp(self):
        self.semester = Semester.objects.get(order=1)
        self.new_semester = Semester.objects.get(order=2)
        self.user = self._create_user()
        self.client.force_authenticate(self.user)

    def _create_user(self):
        from django.contrib.auth import get_user_model
        return get_user_model().objects.create_user(
            username='profile-user',
            password='old-password',
            first_name='Old',
            last_name='Name',
            semester=self.semester,
        )

    def test_profile_updates_name_and_semester(self):
        response = self.client.patch('/api/auth/me/', {
            'first_name': 'New',
            'last_name': 'Student',
            'semester': self.new_semester.pk,
        }, format='json')

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'New')
        self.assertEqual(self.user.last_name, 'Student')
        self.assertEqual(self.user.semester, self.new_semester)

    def test_profile_changes_password(self):
        response = self.client.patch('/api/auth/me/', {
            'current_password': 'old-password',
            'new_password': 'new-secure-password',
            'confirm_password': 'new-secure-password',
        }, format='json')

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('new-secure-password'))

    def test_profile_rejects_wrong_current_password(self):
        response = self.client.patch('/api/auth/me/', {
            'current_password': 'wrong-password',
            'new_password': 'new-secure-password',
            'confirm_password': 'new-secure-password',
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('current_password', response.data)
