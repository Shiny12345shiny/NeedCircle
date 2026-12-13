from django.urls import path
from .views import register_user,user_profile,login_user,logout_user,change_password
from rest_framework_simplejwt.views import TokenRefreshView
urlpatterns = [
    path('register/',register_user, name='register'),
    path('login/', login_user, name='login'),
    path('profile/', user_profile, name='profile'),
    path('logout/', logout_user, name='logout'),
    path('change-password/',change_password, name='change_password'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]