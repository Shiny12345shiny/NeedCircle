from rest_framework.urls import path
from .views import item_list,item_detail

urlpatterns = [
    path('',item_list, name='item_list'),
     path('<int:id>/',item_detail, name='item_detail'),

]
