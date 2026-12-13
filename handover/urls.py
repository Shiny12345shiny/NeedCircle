from django.urls import path
from .views import handover_list, confirm_handover, confirm_return, confirm_return_received

urlpatterns = [
    path('', handover_list, name='handover_list'),
    path('<int:handover_id>/confirm/', confirm_handover, name='confirm_handover'),
    path('<int:handover_id>/confirm-return/', confirm_return, name='confirm_return'),
    path('<int:handover_id>/confirm-return-received/', confirm_return_received, name='confirm_return_received'),
]