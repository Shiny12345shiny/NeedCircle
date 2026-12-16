
import os
import hmac

from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


@csrf_exempt
@require_POST
def create_admin(request):

    setup_secret = os.environ.get("ADMIN_SETUP_SECRET")

    if not setup_secret:
        return JsonResponse(
            {"error": "Admin setup is disabled"},
            status=403
        )

    supplied_secret = request.headers.get(
        "X-Admin-Setup-Secret", ""
    )

    if not hmac.compare_digest(setup_secret, supplied_secret):
        return JsonResponse(
            {"error": "Invalid setup secret"},
            status=403
        )

    username = request.POST.get("username")
    email = request.POST.get("email")
    password = request.POST.get("password")

    if not username or not email or not password:
        return JsonResponse(
            {"error": "Username, email and password are required"},
            status=400
        )

    if len(password) < 12:
        return JsonResponse(
            {"error": "Password must contain at least 12 characters"},
            status=400
        )

    User = get_user_model()

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        }
    )

    user.email = email
    user.is_staff = True
    user.is_superuser = True
    user.is_active = True
    user.set_password(password)
    user.save()

    return JsonResponse({
        "message": "Admin account created successfully",
        "username": user.username,
        "created": created
    })
