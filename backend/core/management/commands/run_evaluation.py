import csv, json, time
from pathlib import Path
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.agents.supervisor import route_request
from core.agents.validation_agent import validate_upload
from core.services.ai import embed, retrieve_drive, answer, LIMITATION_RESPONSE
from core.models import Semester, Subject
from django.conf import settings

TARGETS={'routing':.90,'validation':.90,'schema':1.0,'top3':.85,'grounding':.90,'e2e':.90}
class Command(BaseCommand):
    help='Run labelled sample evaluation datasets against configured LLM providers.'
    def add_arguments(self, parser): parser.add_argument('--output-dir',default='evaluation/reports')
    def handle(self,*args,**opts):
        root=Path(settings.BASE_DIR)/'evaluation'; out=Path(opts['output_dir']); out=out if out.is_absolute() else Path(settings.BASE_DIR)/out; out.mkdir(parents=True,exist_ok=True)
        records=[]; rates={}
        def record(kind,case,expected,actual,ok,model,source_ids=None,schema=None,duration=0,error='',tool_calls=None):
            records.append({'dataset':kind,'case_id':case['id'],'input':json.dumps(case,ensure_ascii=False),'expected':json.dumps(expected,ensure_ascii=False),'actual':json.dumps(actual,ensure_ascii=False),'pass':bool(ok),'model':model,'retrieved_source_ids':json.dumps(source_ids or []),'schema_result':schema,'duration_seconds':round(duration,3),'tool_calls':json.dumps(tool_calls or []),'error':error})
        for kind,filename in [('routing','routing.json'),('validation','document_validation.json'),('top3','retrieval_top3.json'),('grounding','answer_grounding.json')]:
            dataset=json.loads((root/filename).read_text())
            for case in dataset['cases']:
                started=time.perf_counter(); actual=None; ids=[]; schema=None; error=''; expected=None; ok=False
                try:
                    if kind=='routing':
                        actual=route_request(message=case['input'],has_upload=case['has_upload']); workers=[x['worker'] for x in actual['steps']]; expected=case['expected_worker']; ok=expected in workers; schema=actual.get('_schema_valid',True)
                    elif kind=='validation':
                        actual=validate_upload(document_text=case['document_text'],selected_subject=case['selected_subject'],selected_semester=case['selected_semester'],course_outline=case['outline']); expected={'subject_match':case['expected_subject_match'],'semester_match':case['expected_semester_match']}; ok=((actual.get('detected_subject') or '').casefold()==case['selected_subject'].casefold())==expected['subject_match'] and ((actual.get('detected_semester') or '').casefold()==case['selected_semester'].casefold())==expected['semester_match']; schema=True
                    else:
                        sem=Semester.objects.get(order=case['semester_order']); subject=Subject.objects.filter(semester=sem,name=case['subject']).first(); user=get_user_model()(semester=sem,role='student'); vector=embed(case['query']); context,sources=retrieve_drive(user,vector,subject=subject,limit=3); ids=[x['id'] for x in sources]
                        if kind=='top3': actual=[x['name'] for x in sources]; expected=case['expected_source_names']; ok=bool(set(actual)&set(expected)) if expected else bool(actual)
                        else:
                            actual=LIMITATION_RESPONSE if not context else answer(user,case['query'],context=context,subject=subject); expected='Cite retrieved source names'; ok=(not context and actual==LIMITATION_RESPONSE) or (bool(context) and any(x['name'] in actual for x in sources)); schema=None
                except Exception as exc:
                    error=f'{type(exc).__name__}: {exc}'
                    if kind in ('routing','validation'): schema=False
                model=(settings.VALIDATION_LLM_MODEL if kind=='validation' else settings.OLLAMA_EMBEDDING_MODEL if kind=='top3' else settings.SUPERVISOR_LLM_MODEL)
                calls=(['local_faiss_retrieval','supervisor_answer'] if kind=='grounding' else ['local_faiss_retrieval'] if kind=='top3' else ['supervisor_route'] if kind=='routing' else ['upload_validation'])
                record(kind,case,expected,actual,ok,model,ids,schema,time.perf_counter()-started,error,calls)
            subset=[x for x in records if x['dataset']==kind]; rates[kind]=sum(x['pass'] for x in subset)/len(subset) if subset else 0
        schema_rows=[x for x in records if x['dataset'] in ('routing','validation')]; rates['schema']=sum(x['schema_result'] is True for x in schema_rows)/len(schema_rows) if schema_rows else 0
        rates['e2e']=None
        (out/'evaluation_report.json').write_text(json.dumps({'sample_data_warning':'Datasets are synthetic placeholders; replace with real course material. These results are measurements, not achieved proposal claims.','rates':rates,'targets':TARGETS,'records':records},indent=2))
        with (out/'evaluation_report.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]) if records else ['dataset']); writer.writeheader(); writer.writerows(records)
        for key,target in TARGETS.items():
            value=rates.get(key); self.stdout.write(f'{key}: {"not measured" if value is None else f"{value:.1%}"} (proposal target {target:.0%})')
        self.stdout.write(self.style.SUCCESS(f'Reports written to {out}'))
