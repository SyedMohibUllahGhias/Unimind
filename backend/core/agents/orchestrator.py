"""Supervisor-led workflow entry point shared by API views and tests."""
from .supervisor import route_request
from .validation_agent import validate_upload
from .retrieval_agent import retrieve_course_evidence
from .tracing import trace_agent

class UniMindOrchestrator:
    def route_chat(self, *, message, has_upload=False, selected_subject='', selected_semester=''):
        with trace_agent('supervisor', input_summary={
            'message_length': len(message), 'has_upload': has_upload,
            'selected_subject': selected_subject, 'selected_semester': selected_semester,
        }) as trace:
            decision = route_request(
                message=message,
                has_upload=has_upload,
                selected_subject=selected_subject,
                selected_semester=selected_semester,
            )
            trace['decision'] = {k:v for k,v in decision.items() if not k.startswith('_')}
            trace['schema_valid'] = decision.get('_schema_valid', True)
            trace['retry_count'] = decision.get('_retry_count', 0)
            trace['tool_calls'] = decision.get('_tool_calls', [])
            trace['error_type'] = decision.get('_error_type', '')
            return decision

    def validate_document(self, *, document_text, selected_subject, selected_semester, course_outline):
        with trace_agent('validator', input_summary={
            'document_characters': len(document_text),
            'outline_characters': len(course_outline),
            'selected_subject': selected_subject,
            'selected_semester': selected_semester,
        }) as trace:
            try:
                result = validate_upload(
                    document_text=document_text,
                    selected_subject=selected_subject,
                    selected_semester=selected_semester,
                    course_outline=course_outline,
                )
            except Exception as exc:
                trace['schema_valid'] = False
                trace['retry_count'] = 2
                trace['error_type'] = type(exc).__name__
                raise
            trace['schema_valid'] = result.get('_schema_valid', True)
            trace['retry_count'] = result.get('_retry_count', 0)
            trace['tool_calls'] = result.get('_tool_calls', [])
            trace['confidence'] = result.get('confidence')
            return result

    def retrieve(self, *, user, query_embedding, subject=None, limit=5):
        with trace_agent('retrieval', input_summary={'semester_id':user.semester_id,'subject_id':subject.pk if subject else None}) as trace:
            context, sources = retrieve_course_evidence(user=user, query_embedding=query_embedding, subject=subject, limit=limit)
            trace['retrieved_source_ids'] = [item.get('id') for item in sources]
            trace['tool_calls'] = ['local_faiss_retrieval']
            return context, sources
