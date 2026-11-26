"""Persist safe agent metadata; document text is never included."""
import json, logging, time
from contextlib import contextmanager
from django.conf import settings
logger=logging.getLogger('unimind.agents')
@contextmanager

def trace_agent(agent_name: str, *, input_summary: dict):
    started=time.perf_counter(); provider=settings.VALIDATION_LLM_PROVIDER if agent_name=='validator' else settings.SUPERVISOR_LLM_PROVIDER; model=settings.VALIDATION_LLM_MODEL if agent_name=='validator' else settings.SUPERVISOR_LLM_MODEL
    event={'agent':agent_name,'provider':provider,'model':model,'input_summary':input_summary,'tool_calls':[],'retrieved_source_ids':[],'schema_valid':None,'retry_count':0}
    try:
        yield event; event['status']='success'
    except Exception as exc:
        event['status']='error'; event['error_type']=type(exc).__name__; raise
    finally:
        event['duration_ms']=round((time.perf_counter()-started)*1000,2)
        logger.info('agent_execution %s',json.dumps(event,default=str,sort_keys=True))
        try:
            from core.models import AgentTrace
            AgentTrace.objects.create(agent=agent_name,provider=provider,model=model,duration_ms=event['duration_ms'],status=event.get('status','error'),tool_calls=event.get('tool_calls',[]),retrieved_source_ids=event.get('retrieved_source_ids',[]),schema_valid=event.get('schema_valid'),retry_count=event.get('retry_count',0),error_type=event.get('error_type',''),input_summary=input_summary)
        except Exception:
            logger.exception('Could not persist agent trace')
