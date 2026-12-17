from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsJobSeeker(BasePermission):
    """Allow access only to authenticated job seekers."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "job_seeker"
        )


class IsRecruiter(BasePermission):
    """Allow access to recruiters (and administrators)."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("recruiter", "admin")
        )


class IsAdminUserRole(BasePermission):
    """Allow access only to platform administrators."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == "admin" or request.user.is_superuser)
        )


class IsAdminOrReadOnly(BasePermission):
    """Public/authenticated read, administrator write."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == "admin" or request.user.is_superuser)
        )


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission checking ownership via `user` or `owner` attribute."""

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == "admin" or request.user.is_superuser:
            return True
        owner = getattr(obj, "user", None) or getattr(obj, "owner", None) or getattr(obj, "posted_by", None)
        return owner == request.user
