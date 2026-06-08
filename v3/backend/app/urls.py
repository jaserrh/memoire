from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from .views import (
    UserCreateView, ProfileDetailView, UserLoginAPIView, TdGenerationView, TpGenerationView,
    TDListView, TPListView, CourseGenerationView, CourseListView, PlanGenerationView,
    CourseContentGenerationView, ExamGenerationView, ExamListView, ExamEvaluationView,
    ExamEvaluationListView,ConversationCreateView, ConversationListView, ConversationDetailView, ChatSendMessageView,
)



urlpatterns = [
    # Authentication
    path('signup/', UserCreateView.as_view(), name='signup'),
    path('login/', UserLoginAPIView.as_view(), name='login'),
    path('profile/', ProfileDetailView.as_view(), name='profile-detail'),
    path('td-generation/', TdGenerationView.as_view(), name='td-generation'),
    path('tp-generation/', TpGenerationView.as_view(), name='tp-generation'),
    path('tds/', TDListView.as_view(), name='td-list'),
    path('tps/', TPListView.as_view(), name='tp-list'),
    path('course-generation/', CourseGenerationView.as_view(), name='course-generation'),
    path('courses/', CourseListView.as_view(), name='course-list'),
    path('plan-generation/', PlanGenerationView.as_view(), name='plan-generation'),
    path('course-content-generation/', CourseContentGenerationView.as_view(), name='course-content-generation'),
    path('exam-generation/', ExamGenerationView.as_view(), name='exam-generation'),
    path('exams/', ExamListView.as_view(), name='exam-list'),
    path('exam-evaluation/', ExamEvaluationView.as_view(), name='exam-evaluation'),
    path('exam-evaluations/', ExamEvaluationListView.as_view(), name='exam-evaluation-list'),
    path('conversations/', ConversationListView.as_view(), name='conversation-list'),
    path('conversations/create/', ConversationCreateView.as_view(), name='conversation-create'),
    path('conversations/<int:conversation_id>/', ConversationDetailView.as_view(), name='conversation-detail'),
    path('conversations/<int:conversation_id>/chat/', ChatSendMessageView.as_view(), name='chat-send'),
    
    


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
