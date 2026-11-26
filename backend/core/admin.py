from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User,Semester,Subject,DriveConnection,DriveFile,DocumentChunk,ChatSession,ChatMessage,FileSubmission,DriveOAuthState,AgentTrace

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets=BaseUserAdmin.fieldsets + (('University profile',{'fields':('role','semester')}),)
    add_fieldsets=BaseUserAdmin.add_fieldsets + (('University profile',{'fields':('role','semester')}),)

for model in [Semester,Subject,DriveConnection,DriveFile,DocumentChunk,ChatSession,ChatMessage,FileSubmission,DriveOAuthState,AgentTrace]:
    admin.site.register(model)
