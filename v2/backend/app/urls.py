from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from .views import (
    UserCreateView, ProfileDetailView, UserLoginAPIView, TdGenerationView, TpGenerationView,
    TDListView, TPListView, CourseGenerationView, CourseListView, PlanGenerationView,
    CourseContentGenerationView, ExamGenerationView, ExamListView, ExamEvaluationView,
    ExamEvaluationListView, ChatbotView, ChatbotResetView, ChatHistoryView, ChatConversationView,ChatbotUploadPdfView,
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
    path('chatbot/', ChatbotView.as_view(), name='chatbot'),
    path('chatbot/reset/', ChatbotResetView.as_view(), name='chatbot-reset'),
    path('chatbot/history/', ChatHistoryView.as_view(), name='chat-history'),
    path('chatbot/conversation/<int:conversation_id>/', ChatConversationView.as_view(), name='chat-conversation'),
    path('chatbot/upload-pdf/', ChatbotUploadPdfView.as_view(), name='chatbot-upload-pdf'),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
