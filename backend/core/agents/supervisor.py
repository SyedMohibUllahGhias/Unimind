"""Primary agent: ordered workflow planning with a conservative regex fallback."""
import logging
import re
from jsonschema import validate
from core.llm.factory import generate_json
from core.schemas.validation import SUPERVISOR_SCHEMA
from core.prompts.loader import get_prompt
from core.services.ai import classify
\
logger = logging.getLogger('unimind.agents')
SYSTEM = get_prompt('Supervisor Agent')


def route_request(
    *,
    message: str,
    has_upload: bool,
    selected_subject: str = '',
    selected_semester: str = '',
) -> dict:
    
    prompt = f"""Create an ordered workflow plan and return ONLY a JSON object with these exact keys:
            - "steps": array of {{"worker": "upload_validation" | "course_retrieval" | "none", "action": "validate" | "request_approval" | "retrieve" | "answer"}}
            - "clarification_required": boolean
            - "clarification_question": string (empty string "" if clarification_required is false)
            - "reason": string (brief explanation of the routing decision)

            Message: {message}
            Has upload: {has_upload}
            Selected subject: {selected_subject or 'not selected'}
            Selected semester: {selected_semester or 'not selected'}

            Rules:
            - For uploads, validate then request teacher approval.
            - If the user asks for the uploaded document's topics, add upload_validation/answer after validation; derive that answer from the validation result, not from retrieval or indexing of the unapproved upload.
            - Only retrieve separate approved course resources when explicitly requested.
            - Approval is never performed by an agent.
            - Use clarification when course context is essential and missing."""

    error = None
    for attempt in range(2):
        try:
            retry_note = (
                ''
                if not attempt
                else '\nPrevious output was invalid. Return a schema-valid JSON object containing all required keys: steps, clarification_required, clarification_question, reason.'
            )
            result = generate_json('supervisor', system=SYSTEM, prompt=prompt + retry_note)

            if isinstance(result, dict):
                result.setdefault('clarification_required', False)
                result.setdefault('clarification_question', '')
                result.setdefault('reason', 'Routed by supervisor.')

            validate(instance=result, schema=SUPERVISOR_SCHEMA)

            if has_upload:
                steps = result['steps']
                steps[:] = [
                    step
                    for step in steps
                    if not (
                        step.get('worker') == 'upload_validation'
                        and step.get('action') in {'validate', 'request_approval'}
                    )
                    and not (
                        step.get('worker') == 'course_retrieval'
                        and not re.search(
                            r'\b(approved course|approved materials|existing course resources)\b',
                            message,
                            re.I,
                        )
                    )
                ]
                steps.insert(0, {'worker': 'upload_validation', 'action': 'validate'})
                steps.insert(1, {'worker': 'upload_validation', 'action': 'request_approval'})
                if re.search(r'\b(topic|topics|summari[sz]e|what is in|contents)\b', message, re.I) and not any(
                    step.get('worker') == 'upload_validation' and step.get('action') == 'answer'
                    for step in steps
                ):
                    steps.insert(2, {'worker': 'upload_validation', 'action': 'answer'})

            result['_schema_valid'] = True
            result['_retry_count'] = attempt
            result['_tool_calls'] = ['supervisor_generate_json']
            return result
        
        except Exception as exc:
            error = exc
            logging.getLogger(__name__).exception(
                "Supervisor attempt %s failed: %s: %s",
                attempt + 1,
                type(exc).__name__,
                exc,
            )

    intent = classify(message, False, has_upload)
    steps = []
    if has_upload:
        steps = [
            {'worker': 'upload_validation', 'action': 'validate'},
            {'worker': 'upload_validation', 'action': 'request_approval'},
        ]
        if re.search(r'\b(topic|topics|summari[sz]e|what is in|contents)\b', message, re.I):
            steps.append({'worker': 'upload_validation', 'action': 'answer'})
    elif intent == 'course':
        steps = [
            {'worker': 'course_retrieval', 'action': 'retrieve'},
            {'worker': 'course_retrieval', 'action': 'answer'},
        ]
    else:
        steps = [{'worker': 'none', 'action': 'answer'}]

    logger.warning('supervisor_fallback error_type=%s', type(error).__name__)
    
    return {
        'steps': steps,
        'clarification_required': False,
        'clarification_question': '',
        'reason': 'Safe regex fallback used after Supervisor failure.',
        '_schema_valid': False,
        '_retry_count': 2,
        '_fallback': True,
        '_tool_calls': ['supervisor_generate_json'],
        '_error_type': type(error).__name__,
    }