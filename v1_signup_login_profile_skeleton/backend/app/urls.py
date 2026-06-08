from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from .views import (
    UserCreateView, ProfileDetailView, UserLoginAPIView,

)


urlpatterns = [
    # Authentication
    path('signup/', UserCreateView.as_view(), name='signup'),
    path('login/', UserLoginAPIView.as_view(), name='login'),
    path('profile/', ProfileDetailView.as_view(), name='profile-detail'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
