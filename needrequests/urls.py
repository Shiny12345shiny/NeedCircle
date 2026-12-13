from django.urls import path
from .views import needrequest_list, update_needrequest_status,create_needresponse

urlpatterns = [
    path('', needrequest_list, name='needrequest_list'),
    path('<int:request_id>/status/', update_needrequest_status, name='update_needrequest_status'),
      path('<int:request_id>/respond/', create_needresponse, name='create_needresponse'),
]