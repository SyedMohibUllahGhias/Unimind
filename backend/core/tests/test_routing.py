from unittest import TestCase
from unittest.mock import patch
from core.services.ai import classify, norm
from core.schemas.validation import SUPERVISOR_SCHEMA

class RoutingTests(TestCase):
    def test_supervisor_routes_question(self):
        from core.agents.supervisor import route_request
        plan={'steps':[{'worker':'course_retrieval','action':'retrieve'},{'worker':'course_retrieval','action':'answer'}],'clarification_required':False,'clarification_question':'','reason':'Course question'}
        with patch('core.agents.supervisor.generate_json',return_value=plan):
            result=route_request(message='Explain normalization in DBMS',has_upload=False)
        self.assertEqual(result['steps'][0]['worker'],'course_retrieval')
        self.assertTrue(result['_schema_valid'])

    def test_supervisor_mixed_upload_plan_preserves_approval_gate(self):
        from core.agents.supervisor import route_request
        plan={'steps':[{'worker':'upload_validation','action':'validate'},{'worker':'upload_validation','action':'request_approval'},{'worker':'course_retrieval','action':'retrieve'},{'worker':'course_retrieval','action':'answer'}],'clarification_required':False,'clarification_question':'','reason':'Mixed request'}
        with patch('core.agents.supervisor.generate_json',return_value=plan):
            result=route_request(message='Check this lecture and tell me topics',has_upload=True)
        self.assertEqual([x['action'] for x in result['steps'][:2]],['validate','request_approval'])
        self.assertNotIn('approve',[x['action'] for x in result['steps']])

    def test_supervisor_invalid_output_retries_then_falls_back(self):
        from core.agents.supervisor import route_request
        with patch('core.agents.supervisor.generate_json',return_value={'worker':'publish'}):
            result=route_request(message='Explain database normalization',has_upload=False)
        self.assertTrue(result['_fallback']); self.assertFalse(result['_schema_valid'])

    def test_upload_routing_inserts_validation_and_approval_request(self):
        from core.agents.supervisor import route_request
        plan={'steps':[{'worker':'none','action':'answer'}],'clarification_required':False,'clarification_question':'','reason':'Upload'}
        with patch('core.agents.supervisor.generate_json',return_value=plan):
            result=route_request(message='Review this uploaded document',has_upload=True)
        self.assertEqual(result['steps'][:2],[{'worker':'upload_validation','action':'validate'},{'worker':'upload_validation','action':'request_approval'}])

    def test_supervisor_can_request_clarification(self):
        from core.agents.supervisor import route_request
        plan={'steps':[{'worker':'none','action':'answer'}],'clarification_required':True,'clarification_question':'Which semester?','reason':'Missing semester'}
        with patch('core.agents.supervisor.generate_json',return_value=plan):
            result=route_request(message='Find course material',has_upload=False)
        self.assertTrue(result['clarification_required']); self.assertEqual(result['clarification_question'],'Which semester?')

    def test_provider_failure_retries_then_uses_safe_fallback(self):
        from core.agents.supervisor import route_request
        with patch('core.agents.supervisor.generate_json',side_effect=TimeoutError('provider timeout')) as call:
            result=route_request(message='Explain normalization',has_upload=False)
        self.assertTrue(result['_fallback']); self.assertEqual(call.call_count,2)

    def test_schema_disallows_approval_or_publish_actions(self):
        from jsonschema import validate, ValidationError
        valid={'steps':[{'worker':'upload_validation','action':'request_approval'}],'clarification_required':False,'clarification_question':'','reason':'Upload'}
        validate(valid,SUPERVISOR_SCHEMA)
        valid['steps'][0]['action']='publish'
        with self.assertRaises(ValidationError): validate(valid,SUPERVISOR_SCHEMA)

    def test_smalltalk_and_classifier_fallback(self):
        self.assertEqual(classify('hello',False),'chat')
        self.assertEqual(classify('Explain normalization in DBMS',True),'course')
        self.assertEqual(classify('what is this',True,True),'attachment')

    def test_norm(self): self.assertEqual(norm(' What is   RAM? '),'what is ram')
