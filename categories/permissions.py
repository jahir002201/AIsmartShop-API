from rest_framework.permissions import BasePermission


class IsAdminUserRole(BasePermission):
    """
    Only authenticated users with admin role
    can manage categories.
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'admin'
        )
