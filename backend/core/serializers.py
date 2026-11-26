from rest_framework import serializers
from django.conf import settings
import secrets
from django.contrib.auth import get_user_model
from .models import Semester, ChatSession, ChatMessage, FileSubmission

User=get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    username=serializers.CharField(max_length=150)
    email=serializers.EmailField(required=False, allow_blank=True)
    password=serializers.CharField(write_only=True,min_length=8)
    teacher_key=serializers.CharField(write_only=True, required=False, allow_blank=True, trim_whitespace=False)

    class Meta: model=User; fields=('id','username','email','password','first_name','last_name','role','semester','teacher_key')

    def validate(self,attrs):
        if attrs.get('role','student')=='student' and not attrs.get('semester'):
            raise serializers.ValidationError({'semester':'Select a semester for student accounts.'})
        if attrs.get('role')=='teacher':
            supplied_key = attrs.get('teacher_key', '')
            configured_key = getattr(settings, 'TEACHER_REGISTRATION_KEY', '')
            if not configured_key or not supplied_key or not secrets.compare_digest(supplied_key, configured_key):
                raise serializers.ValidationError({'teacher_key': 'A valid teacher registration key is required.'})
            attrs['semester']=None
        return attrs
    
    def create(self,validated_data):
        validated_data.pop('teacher_key', None)
        password=validated_data.pop('password'); user=User(**validated_data); user.set_password(password); user.save(); return user
    
class UserSerializer(serializers.ModelSerializer):
    semester_name=serializers.CharField(source='semester.name',read_only=True)
    class Meta: model=User; fields=('id','username','email','first_name','last_name','role','semester','semester_name')

class SemesterSerializer(serializers.ModelSerializer):
    class Meta: model=Semester; fields=('id','name','order')

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta: model=ChatMessage; fields=('id','role','content','sources','created_at')

class ChatSessionSerializer(serializers.ModelSerializer):
    last_message=serializers.SerializerMethodField()
    class Meta: model=ChatSession; fields=('id','title','semester','created_at','updated_at','last_message')
    
    def get_last_message(self,obj):
        m=obj.messages.order_by('-created_at').first(); return m.content[:120] if m else ''

class SubmissionSerializer(serializers.ModelSerializer):
    uploaded_by_name=serializers.CharField(source='uploaded_by.username',read_only=True)
    subject_name=serializers.CharField(source='subject.name',read_only=True)
    class Meta: model=FileSubmission; fields=('id','original_name','semester','subject','subject_name','uploaded_by_name','verification','status','publish_status','publish_error','published_at','created_at')
