from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from core.views import (
    ChatAskView,ChatMessagesView,
    ChatSessionsView,DriveCallbackView,
    DriveConnectView,DriveStatusView,
    DriveSyncView,HealthView,
    LoginView,MeView,
    RegisterView,SemesterView,
    SubjectView,SubjectOutlineView,SubmissionListView,SubmissionReviewView,RetryPublishView,TeacherUploadView,
)

urlpatterns=[
    path('admin/',admin.site.urls),
    path('api/health/',HealthView.as_view()),
    path('api/auth/register/',RegisterView.as_view()),
    path('api/auth/login/',LoginView.as_view()),
    path('api/auth/refresh/',TokenRefreshView.as_view()),
    path('api/auth/me/',MeView.as_view()),
    path('api/semesters/',SemesterView.as_view()),
    path('api/subjects/',SubjectView.as_view()),
    path('api/subjects/<int:subject_id>/outline/',SubjectOutlineView.as_view()),
    path('api/chats/',ChatSessionsView.as_view()),
    path('api/chats/<int:session_id>/messages/',ChatMessagesView.as_view()),
    path('api/chat/ask/',ChatAskView.as_view()),
    path('api/files/upload/',TeacherUploadView.as_view()),
    path('api/submissions/',SubmissionListView.as_view()),
    path('api/submissions/<int:submission_id>/review/',SubmissionReviewView.as_view()),
    path('api/submissions/<int:submission_id>/retry-publish/',RetryPublishView.as_view()),
    path('api/integrations/google/status/',DriveStatusView.as_view()),
    path('api/integrations/google/connect/',DriveConnectView.as_view()),
    path('api/integrations/google/callback/',DriveCallbackView.as_view()),
    path('api/integrations/google/sync/',DriveSyncView.as_view())
    ]
