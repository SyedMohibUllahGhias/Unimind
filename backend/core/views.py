import os
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from oauthlib.oauth2.rfc6749.errors import OAuth2Error
from .models import Semester, ChatSession, ChatMessage, FileSubmission, DriveConnection, Subject, DriveOAuthState
from .serializers import RegisterSerializer,UserSerializer,SemesterSerializer,ChatSessionSerializer,ChatMessageSerializer,SubmissionSerializer
from .permissions import IsTeacher
from .services.documents import extract_text
from .services.ai import answer,classify,history_text,exact_history,retrieve_history,retrieve_drive,embed,LIMITATION_RESPONSE
from .services.drive import oauth_flow,sync_drive
from .agents.orchestrator import UniMindOrchestrator

from django.db import transaction
from .services.timing import measure
import hashlib
import logging
import re
import time
from concurrent.futures import ThreadPoolExecutor
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

orchestrator = UniMindOrchestrator()
publish_logger = logging.getLogger("unimind.publish")

class HealthView(APIView):
 permission_classes=[AllowAny]
 def get(self,r): return Response({'status':'ok','service':'University AI LMS API'})

class RegisterView(APIView):
 permission_classes=[AllowAny]

 def post(self,r):
  s=RegisterSerializer(data=r.data); s.is_valid(raise_exception=True); u=s.save(); return Response(UserSerializer(u).data,status=201)

class LoginView(APIView):
 permission_classes=[AllowAny]
 
 def post(self,r):
  u=authenticate(username=r.data.get('username'),password=r.data.get('password'))
  if not u: return Response({'detail':'Invalid username or password'},status=400)
  if r.data.get('role') and r.data['role']!=u.role: return Response({'detail':'Selected role does not match this account'},status=403)
  token=RefreshToken.for_user(u); return Response({'access':str(token.access_token),'refresh':str(token),'user':UserSerializer(u).data})

class MeView(APIView):
 def get(self,r): return Response(UserSerializer(r.user).data)
 def patch(self,r):
  allowed_names=('first_name','last_name')
  updated_fields=[]
  for field in allowed_names:
   if field in r.data:
    value=(r.data.get(field) or '').strip()
    if len(value)>150:
     return Response({field:'Keep this value under 150 characters.'},status=400)
    setattr(r.user,field,value)
    updated_fields.append(field)
  if 'semester' in r.data:
   semester_id=r.data.get('semester')
   r.user.semester=get_object_or_404(Semester,pk=semester_id) if semester_id else None
   updated_fields.append('semester')

  current_password=r.data.get('current_password')
  new_password=r.data.get('new_password')
  confirm_password=r.data.get('confirm_password')
  password_change=any(value not in (None,'') for value in (current_password,new_password,confirm_password))
  if password_change:
   if not current_password or not r.user.check_password(current_password):
    return Response({'current_password':'Your current password is incorrect.'},status=400)
   if not new_password:
    return Response({'new_password':'Enter a new password.'},status=400)
   if new_password != confirm_password:
    return Response({'confirm_password':'The new passwords do not match.'},status=400)
   try:
    validate_password(new_password,r.user)
   except DjangoValidationError as exc:
    return Response({'new_password':list(exc.messages)},status=400)
   r.user.set_password(new_password)
   updated_fields.append('password')

  if updated_fields:
   r.user.save(update_fields=updated_fields)
  return Response(UserSerializer(r.user).data)

class SemesterView(APIView):
 permission_classes=[AllowAny]
 def get(self,r): return Response(SemesterSerializer(Semester.objects.order_by('order'),many=True).data)

class ChatSessionsView(APIView):
 def get(self,r): return Response(ChatSessionSerializer(ChatSession.objects.filter(user=r.user).order_by('-updated_at'),many=True).data)
 def post(self,r):
  s=ChatSession.objects.create(user=r.user,semester=r.user.semester,title='New chat'); return Response(ChatSessionSerializer(s).data,status=201)
 def delete(self,r):
  deleted, _ = ChatSession.objects.filter(user=r.user).delete()
  return Response({'deleted_sessions':deleted,'message':'Chat history deleted.'})

class ChatMessagesView(APIView):
 def get(self,r,session_id):
  s=get_object_or_404(ChatSession,user=r.user,pk=session_id); return Response(ChatMessageSerializer(s.messages.order_by('created_at'),many=True).data)
 def delete(self,r,session_id):
  s=get_object_or_404(ChatSession,user=r.user,pk=session_id)
  s.delete()
  return Response({'message':'Chat deleted.'},status=200)

IMAGE_MIME={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp'}
MAX_ATTACH=10*1024*1024

def read_attachment(f):
    """Student chat attachment: read in memory only. Never saved, never sent to Drive."""
    ext=os.path.splitext(f.name)[1].lower()
    if f.size>MAX_ATTACH: raise ValueError('File too large (max 10 MB).')
    if ext not in ('.pdf','.docx','.txt','.md','.csv', *IMAGE_MIME.keys()):
        raise ValueError('Unsupported file. Use PDF, DOCX, TXT, CSV, PNG, JPG or WEBP.')
    import io
    data=f.read(); text=extract_text(io.BytesIO(data),f.name)
    if not text.strip(): raise ValueError('Could not read any text from this file.')
    return text,None

class ChatAskView(APIView):
 def post(self,r):
  q=(r.data.get('message') or '').strip(); sid=r.data.get('session_id') or None
  f=r.FILES.get('attachment')
  if not q and f: q='Please explain this file.'
  if not q: return Response({'detail':'Message is required'},status=400)
  if not r.user.semester_id: return Response({'detail':'Select a semester before chatting'},status=400)
  subject=None
  if r.data.get('subject_id'): subject=Subject.objects.filter(pk=r.data['subject_id'],semester=r.user.semester).first()
  session=get_object_or_404(ChatSession,user=r.user,pk=sid) if sid else ChatSession.objects.create(user=r.user,semester=r.user.semester)
  att_text,att_img=('',None)

  if f:
   try: att_text,att_img=read_attachment(f)
   except ValueError as e: return Response({'detail':str(e)},status=400)
  has_hist=session.messages.exists()
  mode=classify(q,has_hist,bool(f)); sources=[]; vector=None
  history=history_text(session) if mode in ('chat','followup','attachment','course') else ''

  try:
   with ThreadPoolExecutor(max_workers=2) as pool:
    supervisor_future=pool.submit(orchestrator.route_chat,message=q,has_upload=False,selected_subject=subject.name if subject else '',selected_semester=r.user.semester.name)
    initial_course = mode != 'chat' and not f
    embedding_future=pool.submit(embed,q) if initial_course else None
    supervisor_decision=supervisor_future.result()
    precomputed_vector=embedding_future.result() if embedding_future else None

   if supervisor_decision['clarification_required']:
    return Response({'detail': supervisor_decision.get('clarification_question') or supervisor_decision['reason'] or 'Please provide the missing course or semester information.'}, status=400)
   if f:
    mode = 'attachment'  # chat attachments are ephemeral; never treated as teacher submissions
   elif mode=='chat': mode = 'chat'  # only greeting/small-talk bypasses course grounding
   else: mode = 'course'  # fail closed: a non-greeting must pass approved-course retrieval
   result=None
   if mode=='course':
    cached=exact_history(r.user,q,r.user.semester_id,subject.pk if subject else None)
    if cached: result,sources=cached; mode='history'
    else:
     vector=precomputed_vector
     cached=retrieve_history(r.user,vector,r.user.semester_id,subject.pk if subject else None)
     if cached: result,sources=cached; mode='history'
   if result is None:
    context=''
    if mode=='course' and vector is not None:
     context,sources=orchestrator.retrieve(user=r.user,query_embedding=vector,subject=subject)
     if not context:
      result=LIMITATION_RESPONSE; mode='limitation'
     else: mode='drive'
    if result is None: result=answer(r.user,q,history,context,subject,att_text,att_img)

  except Exception as e:
   return Response({'detail':f'AI service error: {e}'},status=502)

  # save after answering so history lookup never matches the current question
  user_msg=ChatMessage.objects.create(session=session,role='user',content=q,embedding=list(vector) if vector is not None else None,sources=([{'attachment':f.name}] if f else [])+[{'subject_id':subject.pk if subject else None}])
  answer_sources=(sources if mode not in ('chat','attachment') else [])
  if mode=='limitation': answer_sources=[{'subject_id':subject.pk if subject else None,'limitation':True}]
  msg=ChatMessage.objects.create(session=session,role='assistant',content=result,sources=answer_sources)
  if session.title=='New chat': session.title=q[:70]
  session.save()
  return Response({'session_id':session.id,'message':ChatMessageSerializer(msg).data,'retrieval':mode,'retrieval_mode':mode,'source_names':[x.get('name') for x in sources if x.get('name')],'source_ids':[x.get('id') for x in sources if x.get('id') is not None]})

class TeacherUploadView(APIView):
 """Create a pending submission. Only a later teacher approval publishes/indexes it."""
 permission_classes=[IsTeacher]
 def post(self,r):
  f=r.FILES.get('file')
  if not f: return Response({'detail':'File is required'},status=400)
  if not r.user.semester_id: return Response({'detail':'Select a semester first'},status=400)
  subject=get_object_or_404(Subject,pk=r.data.get('subject'),semester=r.user.semester)
  timings={}
  data=f.read(); f.seek(0)
  with measure(timings,'hash'):
   digest=hashlib.sha256(data).hexdigest()
  duplicate=FileSubmission.objects.filter(semester=r.user.semester,subject=subject,sha256=digest).first()
  if duplicate:
   return Response({'detail':'This exact document has already been submitted for this subject.','duplicate_submission_id':duplicate.pk},status=409)
  import io

  try:
   with measure(timings,'extract_text'):
    extracted=extract_text(io.BytesIO(data),f.name)
  except Exception as exc: return Response({'detail':f'Document extraction failed: {exc}'},status=400)

  if not extracted.strip(): return Response({'detail':'Could not extract text. Supported: PDF, DOCX, TXT, CSV, PNG, JPG, WEBP.'},status=400)
  topic_request=bool(re.search(r'\b(topic|topics|summari[sz]e|contents)\b',f.name,re.I))
  with measure(timings,'supervisor_call'):
   plan_steps=[{'worker':'upload_validation','action':'validate'},{'worker':'upload_validation','action':'request_approval'}]
   if topic_request: plan_steps.append({'worker':'upload_validation','action':'answer'})
  plan={'steps':plan_steps,'clarification_required':False,'clarification_question':'','reason':'Deterministic teacher-upload workflow.'}

  from .models import AgentTrace
  AgentTrace.objects.create(agent='supervisor',provider='deterministic',model='upload-plan',duration_ms=timings.get('supervisor_call',0),status='success',tool_calls=['deterministic_upload_plan'],schema_valid=True,input_summary={'has_upload':True,'subject_id':subject.pk,'semester_id':r.user.semester_id})

  try:
   with measure(timings,'validation_llm'):
    report=orchestrator.validate_document(document_text=extracted,selected_subject=subject.name,selected_semester=r.user.semester.name,course_outline=subject.outline_text)
  except Exception as exc:
   return Response({'detail':f'Upload validation failed: {exc}'},status=502)

  submission=FileSubmission.objects.create(uploaded_by=r.user,file=f,original_name=f.name,semester=r.user.semester,subject=subject,extracted_text=extracted,verification=report,sha256=digest,status='pending',publish_timings=timings)
  publish_logger.info('upload_timing submission_id=%s timings=%s',submission.pk,timings)
  return Response({'submission':SubmissionSerializer(submission).data,'verification':report,'supervisor_plan':plan['steps'],'topics_from_validation':report.get('matched_topics',[]),'message':'Document analyzed and submitted for teacher approval. It has not been published or indexed.'},status=201)

class SubmissionReviewView(APIView):
 """Teacher-only explicit approval/rejection. Approval is the sole publication gate."""
 permission_classes=[IsTeacher]
 def post(self,r,submission_id):
  decision=(r.data.get('decision') or '').lower()
  if decision not in {'approve','reject'}: return Response({'detail':"decision must be 'approve' or 'reject'."},status=400)
  submission=get_object_or_404(FileSubmission.objects.select_related('subject','semester'),pk=submission_id,semester=r.user.semester)
  if submission.status != 'pending': return Response({'detail':f'Submission is already {submission.status}.'},status=409)
  if decision=='reject':
   submission.status='rejected'; submission.reviewed_by=r.user; submission.save(update_fields=['status','reviewed_by'])
   return Response({'submission':SubmissionSerializer(submission).data,'message':'Submission rejected. It was not published or indexed.'})

  connection=DriveConnection.objects.order_by('-updated_at').first()
  if not connection: return Response({'detail':'Connect the university Drive before approving and publishing.'},status=400)
  from .services.publisher import enqueue_publish
  with transaction.atomic():
   submission.status='approved'; submission.reviewed_by=r.user; submission.publish_status='queued'; submission.publish_error=''; submission.publish_queued_at=timezone.now()
   submission.save(update_fields=['status','reviewed_by','publish_status','publish_error','publish_queued_at'])
   transaction.on_commit(lambda: enqueue_publish(submission.pk))
  submission.refresh_from_db()

  return Response({'submission':SubmissionSerializer(submission).data,'message':'Teacher approval recorded. Publishing and indexing are queued.'},status=202)

class RetryPublishView(APIView):
 permission_classes=[IsTeacher]
 def post(self,r,submission_id):
  submission=get_object_or_404(FileSubmission,pk=submission_id,semester=r.user.semester)
  if submission.status!='approved': return Response({'detail':'Only teacher-approved submissions can be published.'},status=409)
  if submission.publish_status!='failed': return Response({'detail':'Only failed publishing jobs can be retried.'},status=409)
  if not DriveConnection.objects.exists(): return Response({'detail':'Connect the university Drive before retrying.'},status=400)
  from .services.publisher import enqueue_publish
  with transaction.atomic():
   submission.publish_status='queued'; submission.publish_error=''; submission.publish_queued_at=timezone.now()
   submission.save(update_fields=['publish_status','publish_error','publish_queued_at'])
   transaction.on_commit(lambda: enqueue_publish(submission.pk))
  submission.refresh_from_db()

  return Response({'submission':SubmissionSerializer(submission).data,'message':'Publishing retry queued.'},status=202)

class SubmissionListView(APIView):
 permission_classes=[IsTeacher]
 def get(self,r): return Response(SubmissionSerializer(FileSubmission.objects.filter(semester=r.user.semester).order_by('-created_at')[:100],many=True).data)

class DriveStatusView(APIView):
 def get(self,r):
  c=DriveConnection.objects.order_by('-updated_at').first(); return Response({'connected':bool(c),'connected_email':c.connected_email if c else None,'root_folder_configured':bool(os.getenv('GOOGLE_DRIVE_ROOT_FOLDER_ID'))})

class DriveConnectView(APIView):
 permission_classes=[IsTeacher]
 def get(self,r):
  import secrets
  flow=oauth_flow(); state=secrets.token_urlsafe(32); url,_=flow.authorization_url(state=state,access_type='offline',include_granted_scopes='true',prompt='consent'); DriveOAuthState.objects.filter(user=r.user).delete(); DriveOAuthState.objects.create(user=r.user,state=state,code_verifier=flow.code_verifier); return Response({'authorization_url':url})

class DriveCallbackView(APIView):
 permission_classes=[AllowAny]
 def get(self,r):
  state=r.query_params.get('state'); oauth_state=DriveOAuthState.objects.select_related('user').filter(state=state).first()
  if not oauth_state: return Response({'detail':'Invalid or expired Google OAuth state. Start the connection again.'},status=400)
  flow=oauth_flow(code_verifier=oauth_state.code_verifier)
  try: flow.fetch_token(authorization_response=r.build_absolute_uri())
  except OAuth2Error:
   oauth_state.delete()
   return Response({'detail':'Google authorization could not be completed. Start the Drive connection again.'},status=400)
  creds=flow.credentials
  DriveConnection.objects.update_or_create(pk=1,defaults={'connected_by':oauth_state.user,'access_token':creds.token,'refresh_token':creds.refresh_token or '','token_expiry':creds.expiry,'root_folder_id':os.getenv('GOOGLE_DRIVE_ROOT_FOLDER_ID','')})
  oauth_state.delete()
  from django.shortcuts import redirect

  return redirect(os.getenv('FRONTEND_URL','http://localhost:5173')+'/?drive_connected=1')

class DriveSyncView(APIView):
 permission_classes=[IsTeacher]
 def post(self,r):
  c=DriveConnection.objects.order_by('-updated_at').first()
  if not c: return Response({'detail':'Connect the university Drive first'},status=400)
  try: n=sync_drive(c); return Response({'indexed_files':n,'message':'Drive synchronization completed'})
  except Exception as e: return Response({'detail':str(e)},status=400)

class SubjectView(APIView):
 def get(self,r):
  from .models import Subject
  qs=Subject.objects.filter(semester=r.user.semester) if r.user.semester_id else Subject.objects.none()

  return Response([{'id':x.id,'name':x.name,'code':x.code,'semester':x.semester_id,'has_outline':bool(x.outline_text)} for x in qs.order_by('name')])


class SubjectOutlineView(APIView):
 permission_classes=[IsTeacher]
 def post(self,r,subject_id):
  subject=get_object_or_404(Subject,pk=subject_id,semester=r.user.semester)
  uploaded=r.FILES.get('file')
  if uploaded:
   import io
   if not uploaded.name.lower().endswith(('.pdf','.docx')): return Response({'detail':'Outline must be PDF or DOCX.'},status=400)
   try: text=extract_text(io.BytesIO(uploaded.read()),uploaded.name)
   except Exception as exc: return Response({'detail':f'Could not read outline: {exc}'},status=400)
  else: text=(r.data.get('topics') or r.data.get('outline_text') or '').strip()
  if not text: return Response({'detail':'Upload a PDF/DOCX or provide topics text.'},status=400)
  subject.outline_text=text[:50000]; subject.save(update_fields=['outline_text'])

  return Response({'subject_id':subject.pk,'has_outline':True,'outline_text':subject.outline_text})
