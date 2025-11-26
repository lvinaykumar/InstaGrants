"""Authentication and authorization module."""

from .permissions import (
    Permission,
    Role,
    ROLE_PERMISSIONS,
    get_user_permissions,
    get_user_role_in_org,
    is_super_admin,
    user_has_permission,
    assign_org_role,
    remove_org_role,
    get_user_organizations,
    require_permission,
    require_role,
    require_super_admin,
    get_current_user_with_org,
)

__all__ = [
    "Permission",
    "Role",
    "ROLE_PERMISSIONS",
    "get_user_permissions",
    "get_user_role_in_org",
    "is_super_admin",
    "user_has_permission",
    "assign_org_role",
    "remove_org_role",
    "get_user_organizations",
    "require_permission",
    "require_role",
    "require_super_admin",
    "get_current_user_with_org",
]
