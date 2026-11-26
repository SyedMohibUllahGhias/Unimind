from rest_framework.test import APITestCase

from core.models import Semester


class SemesterViewTests(APITestCase):
    def test_semesters_are_available_without_authentication(self):
        response = self.client.get('/api/semesters/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [semester['name'] for semester in response.data],
            [f'Semester {number}' for number in range(1, 9)],
        )
