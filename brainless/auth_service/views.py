from django.shortcuts import render

# Create your views here.
import uuid
from datetime import timedelta
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from auth_service.models import User
from auth_service.serializers import MeSerializer, RegisterSerializer
from auth_service.models import AuthCode
from rest_framework.decorators import api_view, permission_classes
from django.views.decorators.csrf import csrf_exempt

from django.contrib import messages
from django.core.exceptions import ValidationError
from auth_service.validators import email_or_phone_validator, strong_password_validator

def RegisterView(request):
    if request.method == "POST":
        email_or_phone = request.POST.get("email_or_phone", "").strip()
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")
        role = request.POST.get("role", "user")

        context = {
            "email_or_phone": email_or_phone,
            "role": role,   
        }

        # Quick form-level validation
        if not email_or_phone or not password1 or not password2:
            messages.error(request, "All fields are required.")
            return render(request, "register.html", context)

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "register.html", context)
        
        try:
            email_or_phone_validator(email_or_phone)
        except ValidationError as e:
            messages.error(request, e.message)
            return render(request, "register.html", context)

        try:
            strong_password_validator(password1)
        except ValidationError as e:
            messages.error(request, e.message)
            return render(request, "register.html", context)
        
        if User.objects.filter(email_or_phone=email_or_phone).exists():
            messages.error(request, "User with this email or phone already exists.")
            return render(request, "register.html", context)

        # Serializer handles creation
        serializer = RegisterSerializer(data={
            "email_or_phone": email_or_phone,
            "password": password1,
            "role": role
        })

        if not serializer.is_valid():
            error_messages = []
            for field, errors in serializer.errors.items():
                joined = "; ".join([str(e) for e in errors])
                error_messages.append(f"{field}: {joined}")
            messages.error(request, " ".join(error_messages))
            return render(request, "register.html", context)
        try:
            user = serializer.save()
        except Exception:
            messages.error(request, "An error occurred while creating your account.")
            return render(request, "register.html", context)


        messages.success(request, "Account created successfully. Please log in.")
        return redirect("login")



    return render(request, "register.html")
# ---------- HTML LOGIN ----------
@csrf_exempt
def LoginView(request):
    next_url = request.GET.get("next")
    # Provide Jongole dashboard URL as default redirect
    if not next_url:
        next_url = "http://127.0.0.1:8001/dashboard/"

    if request.method == "POST":
        user = authenticate(
            email_or_phone=request.POST["email_or_phone"],
            password=request.POST["password"]
        )
        if not user:
            return render(request, "login.html", {"error": "Invalid credentials"})

        code = AuthCode.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(minutes=1)
        )
        return redirect(f"{next_url}?code={code.value}")

    return render(request, "login.html")






# ---------- TOKEN EXCHANGE ----------
class ExchangeView(APIView):
    def post(self, request):
        code = request.data.get("code")

        auth_code = AuthCode.objects.filter(
            value=code,
            used=False,
            expires_at__gt=timezone.now()
        ).first()

        if not auth_code:
            return Response({"detail": "Invalid code"}, status=400)

        auth_code.used = True
        auth_code.save()

        refresh = RefreshToken.for_user(auth_code.user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })

# ---------- ME ----------
class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(MeSerializer(request.user).data)


# brainless/auth/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response({"detail": "Logged out"}, status=200)
        except Exception:
            return Response(
                {"detail": "Invalid token"},
                status=status.HTTP_400_BAD_REQUEST,
            )
