from unittest import TestCase
from unittest.mock import patch
from core.agents.validation_agent import validate_upload

class ValidationAgentTests(TestCase):
    def _valid(self, subject='Biology', semester='Semester 1', confidence=.9):
        return {'detected_subject':subject,'detected_semester':semester,'matched_topics':['Cells'],'mismatch_reasons':[],'confidence':confidence,'requires_teacher_approval':True,'summary':'Relevant sample lecture.'}

    @patch('core.agents.validation_agent.generate_json')
    def test_matching_document(self, generate):
        generate.return_value=self._valid()
        result=validate_upload(document_text='Biology Semester 1 cells',selected_subject='Biology',selected_semester='Semester 1',course_outline='Cells')
        self.assertEqual(result['mismatch_reasons'],[])
        self.assertTrue(result['requires_teacher_approval'])

    @patch('core.agents.validation_agent.time.sleep')
    @patch('core.agents.validation_agent.generate_json')
    def test_transient_provider_error_retries_with_backoff(self, generate, sleep):
        class ServiceUnavailable(Exception):
            status_code=503

        generate.side_effect=[ServiceUnavailable('temporarily unavailable'),self._valid()]
        result=validate_upload(document_text='Biology Semester 1 cells',selected_subject='Biology',selected_semester='Semester 1',course_outline='Cells')
        self.assertTrue(result['requires_teacher_approval'])
        self.assertEqual(result['_retry_count'],1)
        sleep.assert_called_once_with(1)

    @patch('core.agents.validation_agent.generate_json')
    def test_mismatching_document_gets_deterministic_reason_and_capped_confidence(self, generate):
        generate.return_value=self._valid(subject='Chemistry',semester='Semester 2')
        result=validate_upload(document_text='Chemistry Semester 2',selected_subject='Biology',selected_semester='Semester 1',course_outline='Cells')
        self.assertTrue(any('subject' in x.lower() for x in result['mismatch_reasons']))
        self.assertTrue(any('semester' in x.lower() for x in result['mismatch_reasons']))
        self.assertLessEqual(result['confidence'],.5)

    @patch('core.agents.validation_agent.generate_json')
    def test_no_outline_lowers_confidence(self, generate):
        generate.return_value=self._valid(confidence=.99)
        result=validate_upload(document_text='Biology Semester 1',selected_subject='Biology',selected_semester='Semester 1',course_outline='')
        self.assertLessEqual(result['confidence'],.65)

    @patch('core.agents.validation_agent.generate_json')
    def test_invalid_schema_retries_once_then_raises(self, generate):
        generate.side_effect=[{'not':'valid'}, {'still':'invalid'}]
        with self.assertRaises(ValueError):
            validate_upload(document_text='sample',selected_subject='Biology',selected_semester='Semester 1',course_outline='')
        self.assertEqual(generate.call_count,2)
