from django.test import TestCase
from rest_framework.test import APITestCase

from core.models import Semester, Subject, User


class SubjectCatalogTests(APITestCase):
    def test_all_semesters_have_the_complete_subject_catalog(self):
        expected_counts = {1: 7, 2: 9, 3: 7, 4: 6, 5: 8, 6: 7, 7: 5, 8: 6}

        for order, count in expected_counts.items():
            semester = Semester.objects.get(order=order)
            self.assertEqual(Subject.objects.filter(semester=semester).count(), count)

    def test_subject_api_returns_name_and_course_code(self):
        semester = Semester.objects.get(order=1)
        user = User.objects.create_user(username='catalog-student', password='test-password', semester=semester)
        self.client.force_authenticate(user)

        response = self.client.get('/api/subjects/')

        self.assertEqual(response.status_code, 200)
        subject = next(item for item in response.data if item['code'] == 'GE-161')
        self.assertEqual(subject['name'], 'Introduction to ICT')
