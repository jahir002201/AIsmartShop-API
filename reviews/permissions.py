from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsReviewOwnerOrAdminOrReadOnly(BasePermission):
    """
    Allow public read access.
    Only the review owner or an admin can modify a review.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        if not request.user.is_authenticated:
            return False

        if (
            request.user.is_staff
            or getattr(request.user, "role", None) == "admin"
        ):
            return True

        return obj.user_id == request.user.id
