from django.urls import path
from .views import booking_list,booking_response,booking_cancel,booking_complete,booking_history,get_all,booking_delete

urlpatterns = [
    path('', booking_list, name='booking_list'),
    path('<int:id>/response/',booking_response,name="booking_response"),
    path('<int:id>/cancel/',booking_cancel, name='booking_cancel'),
    path('<int:id>/complete/',booking_complete, name='booking_complete'),
    path('history/',booking_history,name="booking_history"),
    path('<int:pk>/',get_all,name="get_all"),
    path('<int:id>/delete/',booking_delete, name='booking-delete'),
]
