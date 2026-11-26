import os, re
from ..models import ChatMessage, DocumentChunk
from django.db.models import Max, Count
from .vector_store import cached_search
from core.prompts.loader import get_prompt
from core.llm.factory import generate_text
from django.conf import settings
from core.llm.ollama_embeddings import embed_texts
from core.llm.ollama_embeddings import embed_text


DRIVE_MIN_SCORE=float(os.getenv('DRIVE_MIN_SCORE','0.60'))
HISTORY_MIN_SCORE=float(os.getenv('HISTORY_MIN_SCORE','0.90'))

def embed(text):
    return embed_text(text,base_url=settings.OLLAMA_BASE_URL,model=settings.OLLAMA_EMBEDDING_MODEL,timeout=settings.OLLAMA_TIMEOUT)

def embed_many(texts,batch=50,task='search_document'):
    return embed_texts(texts,base_url=settings.OLLAMA_BASE_URL,model=settings.OLLAMA_EMBEDDING_MODEL,timeout=settings.OLLAMA_TIMEOUT,batch=batch,task=task)

# ---------- routing (no API call, instant) ----------
_SMALL=re.compile(r"^\s*(hi+|hello+|hey+|salam|assalam[\w\s-]*|good (morning|afternoon|evening|night)|how are you.*|what'?s up.*|thanks?( you)?.*|thank u.*|ok(ay)?|cool|great|nice|bye|good bye|who are you.*|what can you do.*|help)\W*$",re.I)
_FOLLOW=re.compile(r"\b(above|previous(ly)?|earlier|last (answer|message|reply)|you (said|told|mentioned)|what did (i|you)|explain (that|it|this) (more|again|simply)|(more|another) (detail|example)s?|simplify|shorter|in (urdu|hindi|english|simple words)|continue|go on|elaborate|summari[sz]e (this|that|it|our|the chat)|repeat|again)\b",re.I)

def classify(question, has_history, has_attachment=False):
    if has_attachment: return 'attachment'
    if _SMALL.match(question): return 'chat'
    if has_history and (_FOLLOW.search(question) or len(question.split())<=4): return 'followup'
    return 'course'

def history_text(session, limit=8, exclude_id=None):
    qs=session.messages.order_by('-created_at')
    if exclude_id: qs=qs.exclude(pk=exclude_id)
    rows=list(qs[:limit])[::-1]
    
    return '\n'.join(f"{m.role}: {m.content[:700]}" for m in rows)

LIMITATION_RESPONSE="The approved course materials for this subject/semester do not contain enough information to answer this."

def answer(user, question, history='', context='', subject=None, attachment_text='', image_part=None):
    variant='Student' if user.role=='student' else 'Teacher'
    system=get_prompt(variant)
    parts=[]
    if context: parts.append(f"Approved course sources (cite their file names):\n{context}")
    if attachment_text: parts.append(f"Ephemeral user attachment (not approved course material):\n{attachment_text[:12000]}")
    parts.append(f"Question: {question}")
    if image_part is not None:
        from django.conf import settings
        if settings.SUPERVISOR_LLM_PROVIDER!='gemini': raise RuntimeError('Image attachments currently require Gemini Supervisor.')
        from core.llm.factory import get_provider
        return get_provider('gemini').generate_text(model=settings.SUPERVISOR_LLM_MODEL,system=system,prompt='\n\n'.join(parts))
    
    return generate_text('supervisor',system=system,prompt='\n\n'.join(parts))

# ---------- history reuse ----------
def norm(q): return ' '.join(re.sub(r'[^\w\s]','',q.lower()).split())

def exact_history(user, question, semester_id, subject_id):
    """Zero API call. Same user asked identical question before -> reuse stored answer."""
    n=norm(question)
    if len(n)<8: return None
    qs=ChatMessage.objects.filter(session__user=user,role='user',session__semester_id=semester_id,sources__contains=[{'subject_id':subject_id}]).order_by('-created_at')[:300] if subject_id is not None else ChatMessage.objects.filter(session__user=user,role='user',session__semester_id=semester_id,sources__contains=[{'subject_id':None}]).order_by('-created_at')[:300]
    for m in qs:
        if norm(m.content)==n:
            a=ChatMessage.objects.filter(session=m.session,role='assistant',created_at__gt=m.created_at).order_by('created_at').first()
            if a and (a.sources or a.content==LIMITATION_RESPONSE) and _answer_is_fresh(a,semester_id,subject_id): return a.content, a.sources
   
    return None

def _answer_is_fresh(answer_message, semester_id, subject_id):
    """Cached course answers expire whenever an in-scope approved file changes."""
    from ..models import DriveFile, DocumentChunk
    qs=DriveFile.objects.filter(semester_id=semester_id)
    if subject_id is not None: qs=qs.filter(subject_id=subject_id)
    source_ids={item.get('id') for item in (answer_message.sources or []) if isinstance(item,dict) and item.get('id') is not None}
    if source_ids and qs.filter(pk__in=source_ids).count()!=len(source_ids): return False
    newest_sync=qs.order_by('-synced_at').values_list('synced_at',flat=True).first()
    newest_modified=qs.exclude(modified_time__isnull=True).order_by('-modified_time').values_list('modified_time',flat=True).first()
    chunks=DocumentChunk.objects.filter(file__semester_id=semester_id)
    if subject_id is not None: chunks=chunks.filter(file__subject_id=subject_id)
    newest_chunk_created=chunks.order_by('-created_at').values_list('created_at',flat=True).first()
    newest_chunk_updated=chunks.order_by('-updated_at').values_list('updated_at',flat=True).first()
    
    return all(value is None or value <= answer_message.created_at for value in (newest_sync,newest_modified,newest_chunk_created,newest_chunk_updated))

def retrieve_history(user, vector, semester_id, subject_id=None):
    def load():
        qs=ChatMessage.objects.filter(session__user=user,role='user',session__semester_id=semester_id,embedding__isnull=False,sources__contains=[{'subject_id':subject_id}])
        return list(qs.distinct().only('id','embedding','session_id','created_at'))
    agg=ChatMessage.objects.filter(session__user=user,role='user',session__semester_id=semester_id,embedding__isnull=False,sources__contains=[{'subject_id':subject_id}]).aggregate(n=Count('id'),m=Max('id'))
    m=cached_search(vector,load,scope=f'hist-{user.pk}-{semester_id}-{subject_id}',version=(agg['n'],agg['m']),limit=1)
    if not m or m[0][1]<HISTORY_MIN_SCORE: return None
    prior=m[0][0]
    a=ChatMessage.objects.filter(session_id=prior.session_id,role='assistant',created_at__gt=prior.created_at).order_by('created_at').first()
   
    return (a.content, a.sources) if a and (a.sources or a.content==LIMITATION_RESPONSE) and _answer_is_fresh(a,semester_id,subject_id) else None

# ---------- Drive RAG (local index only, never calls Drive) ----------
def retrieve_drive(user, vector, subject=None, limit=5):
    base=DocumentChunk.objects.filter(file__semester=user.semester_id,embedding__isnull=False)
    scope=f'docs-{user.semester_id}'
    if subject: base=base.filter(file__subject=subject); scope+=f'-{subject.pk}'
    agg=base.aggregate(n=Count('id'),m=Max('id'))
    hits=cached_search(vector,lambda:list(base.select_related('file')),scope=scope,version=(agg['n'],agg['m']),limit=limit)
    hits=[(r,s) for r,s in hits if s>=DRIVE_MIN_SCORE]
    context_parts=[]
    seen=set(); sources=[]

    if subject and subject.outline_text.strip():
        context_parts.append(
            f"Source: {subject.name} - Official Course Outline\n{subject.outline_text.strip()}"
        )
        sources.append({
            'name':f"{subject.name} - Official Course Outline",
            'outline':True,
        })

    context_parts.extend(f"Source: {r.file.name}\n{r.text}" for r,_ in hits)
    context='\n\n'.join(context_parts)
    for r,_ in hits:
        if r.file.name not in seen: seen.add(r.file.name); sources.append({'id':r.file_id,'name':r.file.name,'url':r.file.web_view_link})
   
    return context,sources
