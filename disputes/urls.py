from django.urls import path
from .views import (
    dispute_list,
    dispute_admin,
    owner_response,
    upload_evidence,
    upload_condition_evidence,
    submit_appeal,
    admin_appeal_review,
    dispute_history
)

urlpatterns = [
    path('', dispute_list, name='dispute_list'),
    path('admin/', dispute_admin, name='dispute_admin'),
    path('<int:dispute_id>/owner-response/', owner_response, name='owner_response'),
    path('<int:dispute_id>/evidence/',upload_evidence,name='upload_evidence'),
    path('<int:dispute_id>/appeal/',submit_appeal,name='submit_appeal'),
    path('appeals/admin/',admin_appeal_review, name='admin_appeal_review'),
    path('<int:dispute_id>/history/', dispute_history,name='dispute_history'),
    path('condition-evidence/<int:condition_id>/',upload_condition_evidence,name='upload_condition_evidence'),
]