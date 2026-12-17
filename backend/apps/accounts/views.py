from django.conf import settings
from django.core.mail import send_mail
import httpx
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser, VerificationCode
from .serializers import (
    ForgotPasswordSerializer,
    GoogleAuthSerializer,
    LoginSerializer,
    RegisterSerializer,
    ResendOTPSerializer,
    ResetPasswordSerializer,
    RoleSelectionSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)


def _issue_tokens(user):
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.role
    refresh["email"] = user.email
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


def _send_otp_email(user, code, purpose):
    subject = (
        "CareerHub - Verify your email address"
        if purpose == VerificationCode.Purpose.EMAIL_VERIFY
        else "CareerHub - Password Reset Code"
    )
    message = (
        f"Hi {user.full_name or user.email},\n\n"
        f"Your CareerHub verification code is: {code}\n"
        "This code expires in 15 minutes.\n\n"
        "If you did not request this, please ignore this email."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        otp = VerificationCode.issue_code(user, VerificationCode.Purpose.EMAIL_VERIFY)
        _send_otp_email(user, otp.code, otp.purpose)
        tokens = _issue_tokens(user)
        payload = {
            "user": UserSerializer(user).data,
            "tokens": tokens,
            "verification_sent": True,
        }
        if settings.DEBUG:
            payload["dev_otp_hint"] = otp.code
        return Response(payload, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = _issue_tokens(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "tokens": tokens,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        code = serializer.validated_data["code"].strip()

        user = CustomUser.objects.filter(email=email).first()
        if not user:
            return Response({"detail": "Account not found."}, status=status.HTTP_404_NOT_FOUND)

        otp = VerificationCode.objects.filter(
            user=user,
            purpose=VerificationCode.Purpose.EMAIL_VERIFY,
            code=code,
            is_used=False,
        ).first()
        if not otp or not otp.is_valid():
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        otp.is_used = True
        otp.save(update_fields=["is_used"])
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
        return Response(
            {"detail": "Email verified successfully.", "user": UserSerializer(user).data},
            status=status.HTTP_200_OK,
        )


class ResendOTPView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        purpose = serializer.validated_data["purpose"]
        user = CustomUser.objects.filter(email=email).first()
        if user:
            otp = VerificationCode.issue_code(user, purpose)
            _send_otp_email(user, otp.code, purpose)
            resp = {"detail": "If the account exists, a verification code has been sent."}
            if settings.DEBUG:
                resp["dev_otp_hint"] = otp.code
            return Response(resp, status=status.HTTP_200_OK)
        return Response(
            {"detail": "If the account exists, a verification code has been sent."},
            status=status.HTTP_200_OK,
        )


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = CustomUser.objects.filter(email=email).first()
        resp = {"detail": "If an account with that email exists, a reset code was sent."}
        if user:
            otp = VerificationCode.issue_code(user, VerificationCode.Purpose.PASSWORD_RESET)
            _send_otp_email(user, otp.code, otp.purpose)
            if settings.DEBUG:
                resp["dev_otp_hint"] = otp.code
        return Response(resp, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        code = serializer.validated_data["code"].strip()
        new_password = serializer.validated_data["new_password"]

        user = CustomUser.objects.filter(email=email).first()
        if not user:
            return Response({"detail": "Invalid reset request."}, status=status.HTTP_400_BAD_REQUEST)

        otp = VerificationCode.objects.filter(
            user=user,
            purpose=VerificationCode.Purpose.PASSWORD_RESET,
            code=code,
            is_used=False,
        ).first()
        if not otp or not otp.is_valid():
            return Response(
                {"detail": "Invalid or expired reset code."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        otp.is_used = True
        otp.save(update_fields=["is_used"])
        user.set_password(new_password)
        user.save(update_fields=["password"])
        return Response({"detail": "Password has been reset successfully."}, status=status.HTTP_200_OK)


class GoogleAuthView(APIView):
    """Verify Google ID token via Google's tokeninfo endpoint when GOOGLE_OAUTH_CLIENT_ID is set."""

    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        client_id = settings.GOOGLE_OAUTH_CLIENT_ID
        if not client_id:
            return Response(
                {
                    "detail": "Google authentication is not configured on this server. Set GOOGLE_OAUTH_CLIENT_ID.",
                    "configured": False,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        id_token = serializer.validated_data["id_token"]
        requested_role = serializer.validated_data["role"]

        try:
            resp = httpx.get(
                "https://oauth2.googleapis.com/tokeninfo",
                params={"id_token": id_token},
                timeout=10.0,
            )
            if resp.status_code != 200:
                return Response(
                    {"detail": "Invalid Google ID token."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )
            info = resp.json()
        except httpx.HTTPError:
            return Response(
                {"detail": "Unable to verify Google token at this time."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if info.get("aud") != client_id:
            return Response(
                {"detail": "Google token audience mismatch."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        email = (info.get("email") or "").strip().lower()
        sub = info.get("sub")
        name = info.get("name", "")
        if not email or not sub:
            return Response(
                {"detail": "Google account missing required email information."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = CustomUser.objects.filter(google_sub=sub).first() or CustomUser.objects.filter(email=email).first()
        if not user:
            user = CustomUser.objects.create_user(
                email=email,
                full_name=name,
                role=requested_role,
                auth_provider="google",
                google_sub=sub,
                is_email_verified=True,
            )
        else:
            if not user.google_sub:
                user.google_sub = sub
                user.is_email_verified = True
                user.save(update_fields=["google_sub", "is_email_verified"])

        tokens = _issue_tokens(user)
        return Response({"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = RoleSelectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Only non-admin users can switch between job_seeker and recruiter during onboarding
        if request.user.role == CustomUser.Role.ADMIN:
            return Response(
                {"detail": "Administrator role cannot be changed via self-service."},
                status=status.HTTP_403_FORBIDDEN,
            )
        request.user.role = serializer.validated_data["role"]
        request.user.save(update_fields=["role"])
        return Response(UserSerializer(request.user).data)
