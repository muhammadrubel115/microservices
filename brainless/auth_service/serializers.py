from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from auth_service.validators import email_or_phone_validator, strong_password_validator
User = get_user_model()



class MeSerializer(serializers.Serializer):
    id = serializers.UUIDField(source="user_uuid")
    email_or_phone = serializers.CharField()
    role = serializers.CharField()
    is_active = serializers.BooleanField()

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def save(self):
        RefreshToken(self.validated_data["refresh"]).blacklist()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["email_or_phone", "password", "role"]

    def validate_email_or_phone(self, value):
        # Use our centralized validator which raises Django ValidationError
        try:
            email_or_phone_validator(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.messages)
        # Uniqueness check
        if User.objects.filter(email_or_phone=value).exists():
            raise serializers.ValidationError("A user with this email or phone already exists.")
        return value

    # Optionally add password validation (if you have a custom strong_password_validator,
    # call it here similar to above).
    def validate_password(self, value):
     
        try:
            strong_password_validator(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user
