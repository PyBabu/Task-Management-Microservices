from django.urls import path
from .views import register_user,login_user,user_profile,health_check

urlpatterns = [
    path('register/', register_user, name='register'),
    path('login/', login_user, name='login'),
    path('profile/', user_profile, name='profile'),
    path('health/', health_check, name='health'),
]