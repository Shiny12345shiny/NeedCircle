from rest_framework.urls import  path
from .views import condition_list
urlpatterns=[path('',condition_list,name="condition_list"),]