from django.db import models
from django.contrib.auth.models import AbstractUser
from .fields import EncryptedTextField

class User(AbstractUser):
    ROLE_CHOICES=(('teacher','Teacher'),('student','Student'))
    role=models.CharField(max_length=12,choices=ROLE_CHOICES,default='student')
    semester=models.ForeignKey('Semester',null=True,blank=True,on_delete=models.SET_NULL,related_name='users')

class Semester(models.Model):
    name=models.CharField(max_length=80,unique=True)
    order=models.PositiveSmallIntegerField(unique=True)
    def __str__(self): return self.name

class Subject(models.Model):
    semester=models.ForeignKey(Semester,on_delete=models.CASCADE,related_name='subjects')
    name=models.CharField(max_length=160)
    code=models.CharField(max_length=20,blank=True)
    outline_text=models.TextField(blank=True)
    drive_folder_id=models.CharField(max_length=255,blank=True)
    class Meta: unique_together=('semester','name')
    def __str__(self): return f'{self.semester} - {self.name}'

class DriveConnection(models.Model):
    connected_by=models.ForeignKey(User,on_delete=models.SET_NULL,null=True)
    access_token=EncryptedTextField()
    refresh_token=EncryptedTextField(blank=True)
    token_expiry=models.DateTimeField(null=True,blank=True)
    root_folder_id=models.CharField(max_length=255,blank=True)
    connected_email=models.EmailField(blank=True)
    updated_at=models.DateTimeField(auto_now=True)

class DriveFile(models.Model):
    drive_id=models.CharField(max_length=255,unique=True)
    name=models.CharField(max_length=255)
    mime_type=models.CharField(max_length=150,blank=True)
    semester=models.ForeignKey(Semester,null=True,on_delete=models.SET_NULL)
    subject=models.ForeignKey(Subject,null=True,on_delete=models.SET_NULL)
    modified_time=models.DateTimeField(null=True,blank=True)
    web_view_link=models.URLField(blank=True)
    extracted_text=models.TextField(blank=True)
    synced_at=models.DateTimeField(auto_now=True)

class DocumentChunk(models.Model):
    file=models.ForeignKey(DriveFile,on_delete=models.CASCADE,related_name='chunks')
    text=models.TextField()
    embedding=models.JSONField(null=True,blank=True)
    chunk_index=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

class ChatSession(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='chat_sessions')
    title=models.CharField(max_length=180,default='New chat')
    semester=models.ForeignKey(Semester,null=True,on_delete=models.SET_NULL)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

class ChatMessage(models.Model):
    ROLE_CHOICES=(('user','User'),('assistant','Assistant'))
    session=models.ForeignKey(ChatSession,on_delete=models.CASCADE,related_name='messages')
    role=models.CharField(max_length=12,choices=ROLE_CHOICES,default='user')
    content=models.TextField()
    sources=models.JSONField(default=list,blank=True)
    embedding=models.JSONField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

class FileSubmission(models.Model):
    STATUS=(('pending','Pending'),('approved','Approved'),('rejected','Rejected'))
    uploaded_by=models.ForeignKey(User,on_delete=models.CASCADE)
    file=models.FileField(upload_to='submissions/%Y/%m/')
    original_name=models.CharField(max_length=255)
    semester=models.ForeignKey(Semester,on_delete=models.CASCADE)
    subject=models.ForeignKey(Subject,on_delete=models.CASCADE)
    extracted_text=models.TextField(blank=True)
    verification=models.JSONField(default=dict,blank=True)
    sha256=models.CharField(max_length=64,blank=True,db_index=True)
    status=models.CharField(max_length=12,choices=STATUS,default='pending')
    publish_status=models.CharField(max_length=20,choices=[('not_published','Not published'),('queued','Queued'),('publishing','Publishing'),('published','Published'),('failed','Failed')],default='not_published')
    publish_error=models.TextField(blank=True)
    published_at=models.DateTimeField(null=True,blank=True)
    drive_file_id=models.CharField(max_length=255,blank=True)
    publish_timings=models.JSONField(default=dict,blank=True)
    publish_attempts=models.PositiveIntegerField(default=0)
    publish_queued_at=models.DateTimeField(null=True,blank=True)
    reviewed_by=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='reviewed_submissions')
    created_at=models.DateTimeField(auto_now_add=True)


class DriveOAuthState(models.Model):
    state=models.CharField(max_length=128,unique=True)
    code_verifier=models.CharField(max_length=128,blank=True,default='')
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    created_at=models.DateTimeField(auto_now_add=True)


class AgentTrace(models.Model):
    agent=models.CharField(max_length=40)
    provider=models.CharField(max_length=40,blank=True)
    model=models.CharField(max_length=120,blank=True)
    duration_ms=models.FloatField(default=0)
    status=models.CharField(max_length=20,default='success')
    tool_calls=models.JSONField(default=list,blank=True)
    retrieved_source_ids=models.JSONField(default=list,blank=True)
    schema_valid=models.BooleanField(null=True,blank=True)
    retry_count=models.PositiveSmallIntegerField(default=0)
    error_type=models.CharField(max_length=120,blank=True)
    input_summary=models.JSONField(default=dict,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
