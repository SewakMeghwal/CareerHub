from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    profile_completion = serializers.SerializerMethodField()
    onboarding_completed = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "email",
            "full_name",
            "role",
            "is_active",
            "is_email_verified",
            "auth_provider",
            "created_at",
            "profile_completion",
            "onboarding_completed",
        ]
        read_only_fields = ["id", "is_email_verified", "auth_provider", "created_at"]

    def get_profile_completion(self, obj):
        profile = getattr(obj, "profile", None)
        return profile.profile_completion_pct if profile else 0

    def get_onboarding_completed(self, obj):
        profile = getattr(obj, "profile", None)
        return profile.onboarding_completed if profile else False


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=150)
    role = serializers.ChoiceField(
        choices=[CustomUser.Role.JOB_SEEKER, CustomUser.Role.RECRUITER],
        default=CustomUser.Role.JOB_SEEKER,
    )

    def validate_email(self, value):
        normalized = value.strip().lower()
        if CustomUser.objects.filter(email=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return CustomUser.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data["full_name"].strip(),
            role=validated_data["role"],
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].strip().lower()
        password = attrs["password"]
        user = authenticate(request=self.context.get("request"), username=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        attrs["user"] = user
        return attrs


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=12)


class ResendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    purpose = serializers.ChoiceField(
        choices=["email_verify", "password_reset"],
        default="email_verify",
    )


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=12)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class GoogleAuthSerializer(serializers.Serializer):
    id_token = serializers.CharField()
    role = serializers.ChoiceField(
        choices=[CustomUser.Role.JOB_SEEKER, CustomUser.Role.RECRUITER],
        default=CustomUser.Role.JOB_SEEKER,
    )


class RoleSelectionSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=[CustomUser.Role.JOB_SEEKER, CustomUser.Role.RECRUITER]
    )
