"""Centralized, server-side authorization for company operational APIs."""

from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from apps.dependencies.auth import get_current_company_user
from apps.models.user import User


# Permissions are intentionally explicit.  Adding an endpoint must include a
# permission rather than relying on dashboard visibility rules.
ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "Super Admin": frozenset({"platform:read", "platform:write"}),
    "Admin": frozenset({"operations:read", "operations:write"}),
    "Operations Director": frozenset({"operations:read", "operations:write"}),
    "CEO": frozenset({"operations:read"}),
    "Business Analyst": frozenset({"operations:read"}),
    "Customer Success Manager": frozenset({
        "operations:read",
        "customers:write",
    }),
    "Support Agent": frozenset({"operations:read"}),
}


def user_permissions(current_user: User) -> frozenset[str]:
    """Return permissions for the user's current database-backed role."""
    role = current_user.role
    role_name = role.role_name if role else None
    permissions = ROLE_PERMISSIONS.get(role_name, frozenset())

    # Operations administrators can manage every currently exposed
    # operational resource without each router duplicating the policy.
    if "operations:write" in permissions:
        return permissions | frozenset({"customers:write"})

    return permissions


def require_permission(permission: str) -> Callable:
    """Create a FastAPI dependency that denies an ungranted action."""

    def permission_dependency(
        current_user: User = Depends(get_current_company_user),
    ) -> User:
        if permission not in user_permissions(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return permission_dependency
