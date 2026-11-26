import os, io
from datetime import timezone as datetime_timezone
from urllib.parse import parse_qs, unquote, urlparse
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
from django.utils import timezone, dateparse
from django.conf import settings
from ..models import DriveConnection, DriveFile, Semester, Subject, DocumentChunk
from .documents import extract_text,chunks
from .ai import embed_many
SCOPES=['https://www.googleapis.com/auth/drive']


def _as_utc(value):
    if timezone.is_naive(value):
        return value.replace(tzinfo=datetime_timezone.utc)
    return value.astimezone(datetime_timezone.utc)


def _drive_folder_id(value):
    value=(value or '').strip()
    parsed=urlparse(value)
    if not parsed.scheme and not parsed.netloc:
        return value
    segments=[unquote(segment) for segment in parsed.path.split('/') if segment]
    if 'folders' in segments:
        index=segments.index('folders')
        if index+1<len(segments):
            return segments[index+1]
    query_id=parse_qs(parsed.query).get('id')
    if query_id and query_id[0]:
        return query_id[0]
    raise ValueError('The Google Drive root setting must be a folder ID or a Google Drive folder URL.')


def oauth_flow(code_verifier=None):
    redirect_uri=os.getenv('GOOGLE_OAUTH_REDIRECT_URI')
    if settings.DEBUG and urlparse(redirect_uri or '').hostname in ('localhost','127.0.0.1','::1'):
        os.environ['OAUTHLIB_INSECURE_TRANSPORT']='1'
    config={'web':{'client_id':os.getenv('GOOGLE_OAUTH_CLIENT_ID'),'client_secret':os.getenv('GOOGLE_OAUTH_CLIENT_SECRET'),'redirect_uris':[redirect_uri],'auth_uri':'https://accounts.google.com/o/oauth2/auth','token_uri':'https://oauth2.googleapis.com/token'}}
  
    return Flow.from_client_config(config,scopes=SCOPES,redirect_uri=redirect_uri,code_verifier=code_verifier)

def credentials(connection):
    expiry=connection.token_expiry
    if expiry and timezone.is_aware(expiry):
        expiry=expiry.astimezone(datetime_timezone.utc).replace(tzinfo=None)

    return Credentials(token=connection.access_token,refresh_token=connection.refresh_token,token_uri='https://oauth2.googleapis.com/token',client_id=os.getenv('GOOGLE_OAUTH_CLIENT_ID'),client_secret=os.getenv('GOOGLE_OAUTH_CLIENT_SECRET'),scopes=SCOPES,expiry=expiry)

def drive_service(connection):
    creds=credentials(connection)
    original_refresh=creds.refresh
    def refresh_and_persist(request):
        original_refresh(request)
        expiry=creds.expiry
        if expiry and timezone.is_aware(expiry): expiry=expiry.astimezone(datetime_timezone.utc).replace(tzinfo=None)
        DriveConnection.objects.filter(pk=connection.pk).update(access_token=creds.token,token_expiry=expiry)
    creds.refresh=refresh_and_persist
    service=build('drive','v3',credentials=creds,cache_discovery=False)
    service._unimind_credentials=creds
    service._unimind_connection_id=connection.pk

    return service


def _persist_refreshed_credentials(service):
    creds=getattr(service,'_unimind_credentials',None)
    connection_id=getattr(service,'_unimind_connection_id',None)
    if not creds or not connection_id: return
    if creds.token:
        expiry=creds.expiry
        if expiry and timezone.is_aware(expiry): expiry=expiry.astimezone(datetime_timezone.utc).replace(tzinfo=None)
        DriveConnection.objects.filter(pk=connection_id).update(access_token=creds.token,token_expiry=expiry)

def sync_drive(connection):
    service=drive_service(connection); root=connection.root_folder_id or os.getenv('GOOGLE_DRIVE_ROOT_FOLDER_ID','')
    if not root: raise ValueError('Set the shared Drive root folder ID in the integration settings or .env')
    root=_drive_folder_id(root)
    folders=service.files().list(q=f"'{root}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false",fields='files(id,name)',supportsAllDrives=True,includeItemsFromAllDrives=True).execute().get('files',[])
    count=0
    for folder in folders:
        semester,_=Semester.objects.get_or_create(name=folder['name'],defaults={'order':Semester.objects.count()+1})
        subjects=service.files().list(q=f"'{folder['id']}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false",fields='files(id,name)',supportsAllDrives=True,includeItemsFromAllDrives=True).execute().get('files',[])
        for sf in subjects:
            subject,_=Subject.objects.get_or_create(semester=semester,name=sf['name'],defaults={'drive_folder_id':sf['id']})
            if subject.drive_folder_id != sf['id']:
                subject.drive_folder_id=sf['id']; subject.save(update_fields=['drive_folder_id'])
            docs=service.files().list(q=f"'{sf['id']}' in parents and trashed=false",fields='files(id,name,mimeType,modifiedTime,webViewLink)',supportsAllDrives=True,includeItemsFromAllDrives=True).execute().get('files',[])
            for meta in docs:
                if meta['mimeType'] not in ['application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document','text/plain','text/csv','image/png','image/jpeg','image/webp']: continue
                remote_modified=dateparse.parse_datetime(meta.get('modifiedTime',''))
                item=DriveFile.objects.filter(drive_id=meta['id']).first()
                if item and item.extracted_text and item.modified_time and remote_modified and _as_utc(item.modified_time) >= _as_utc(remote_modified):
                    continue
                if item is None:
                    item=DriveFile(drive_id=meta['id'])
                item.name=meta['name']; item.mime_type=meta['mimeType']; item.semester=semester; item.subject=subject
                item.web_view_link=meta.get('webViewLink',''); item.modified_time=remote_modified; item.save()
                request=service.files().get_media(fileId=meta['id'],supportsAllDrives=True); buf=io.BytesIO(); downloader=MediaIoBaseDownload(buf,request); done=False
                while not done: _,done=downloader.next_chunk()
                buf.seek(0); text=extract_text(buf,meta['name']); item.extracted_text=text; item.save()
                if 'outline' in meta['name'].lower():
                    subject.outline_text=text; subject.save(update_fields=['outline_text'])
                index_text(item,text)
                count+=1

    return count


def index_text(item, text):
    parts=chunks(text); item.chunks.all().delete()
    if not parts: return 0
    vectors=embed_many(parts)
    DocumentChunk.objects.bulk_create([DocumentChunk(file=item,text=t,chunk_index=i,embedding=v) for i,(t,v) in enumerate(zip(parts,vectors))])

    return len(parts)


def _find_or_create_folder(service, parent_id, name):
    escaped_name=name.replace('\\','\\\\').replace("'","\\'")
    query=f"'{parent_id}' in parents and name = '{escaped_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    folders=service.files().list(q=query,fields='files(id,name)',supportsAllDrives=True,includeItemsFromAllDrives=True).execute().get('files',[])
    if folders: return folders[0]['id']
    created=service.files().create(body={'name':name,'mimeType':'application/vnd.google-apps.folder','parents':[parent_id]},fields='id',supportsAllDrives=True).execute()

    return created['id']


def ensure_subject_folder(connection, subject, service=None, timings=None):
    if subject.drive_folder_id: return subject.drive_folder_id
    root=connection.root_folder_id or os.getenv('GOOGLE_DRIVE_ROOT_FOLDER_ID','')
    if not root: raise ValueError('Set the shared Drive root folder ID before uploading to Drive.')
    root=_drive_folder_id(root)
    service=service or drive_service(connection)
    try:
        semester_folder=_find_or_create_folder(service,root,subject.semester.name)
        subject_folder=_find_or_create_folder(service,semester_folder,subject.name)
    finally:
        _persist_refreshed_credentials(service)
    subject.drive_folder_id=subject_folder
    subject.save(update_fields=['drive_folder_id'])

    return subject_folder


def publish_submission(connection, submission, service=None, timings=None):
    """Upload only; caller persists returned ID before attempting embeddings."""
    service = service or drive_service(connection)
    if timings is None:
        subject_folder=ensure_subject_folder(connection,submission.subject,service)
    else:
        from .timing import measure
        with measure(timings,'drive_folder'):
            subject_folder=ensure_subject_folder(connection,submission.subject,service)
    path=submission.file.path
    size=os.path.getsize(path)
    upload_options={'resumable': size >= 5 * 1024 * 1024}
    if size >= 5 * 1024 * 1024: upload_options['chunksize']=8 * 1024 * 1024
    media=MediaFileUpload(path,**upload_options)
    metadata={'name':submission.original_name,'parents':[subject_folder]}
    try:
        created=service.files().create(body=metadata,media_body=media,fields='id,name,mimeType,webViewLink,modifiedTime',supportsAllDrives=True).execute()
        # Persist the remote ID before token persistence or embedding can fail.
        from ..models import FileSubmission
        FileSubmission.objects.filter(pk=submission.pk).update(drive_file_id=created['id'])
        return created
    finally:
        _persist_refreshed_credentials(service)


def upload_and_index(connection, submission):
    """Legacy synchronous helper retained for compatibility with existing callers/tests."""
    created=publish_submission(connection,submission)
    item,_=DriveFile.objects.update_or_create(drive_id=created['id'],defaults={'name':created['name'],'mime_type':created.get('mimeType',''),'semester':submission.semester,'subject':submission.subject,'web_view_link':created.get('webViewLink',''),'modified_time':dateparse.parse_datetime(created.get('modifiedTime','') or ''),'extracted_text':submission.extracted_text})
    index_text(item,submission.extracted_text)
    if 'outline' in submission.original_name.lower():
        submission.subject.outline_text=submission.extracted_text; submission.subject.save(update_fields=['outline_text'])

    return created
