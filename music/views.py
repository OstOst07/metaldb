from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json


@csrf_exempt
def login_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    user = authenticate(
        username=data.get("username"),
        password=data.get("password")
    )

    if user:
        return JsonResponse({"message": "Login successful"})
    return JsonResponse({"error": "Invalid credentials"}, status=401)

from django.http import HttpResponse

def home(request):
    return HttpResponse("Hello World 🤘 Welcome to MetalDB")

from django.contrib.auth import logout

@csrf_exempt
def logout_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    logout(request)

    return JsonResponse({
        "message": "Logout successful"
    })

from django.contrib.auth.decorators import login_required, user_passes_test


def is_admin(user):
    return user.groups.filter(name="Admin").exists()


@login_required
@user_passes_test(is_admin)
def admin_only_view(request):
    return JsonResponse({
        "message": "Admin access granted"
    })