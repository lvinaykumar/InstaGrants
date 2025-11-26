"""Role-Based Access Control (RBAC) permissions module.

This module provides:
- Permission definitions
- Role checking utilities
- FastAPI dependencies for route protection
"""

from enum import Enum
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from instagrants.db.client import get_admin_client


class Permission(str, Enum):
    """Available permissions in the system."""

    # Organization permissions
    ORG_READ = "org:read"
    ORG_WRITE = "org:write"
    ORG_DELETE = "org:delete"
    ORG_SETTINGS = "org:settings"

    # Member management
    MEMBERS_READ = "members:read"
    MEMBERS_WRITE = "members:write"
    MEMBERS_DELETE = "members:delete"

    # Proposal permissions
    PROPOSALS_READ = "proposals:read"
    PROPOSALS_WRITE = "proposals:write"
    PROPOSALS_DELETE = "proposals:delete"
    PROPOSALS_SUBMIT = "proposals:submit"

    # Grant permissions
    GRANTS_READ = "grants:read"
    GRANTS_WRITE = "grants:write"

    # Document permissions
    DOCUMENTS_READ = "documents:read"
    DOCUMENTS_WRITE = "documents:write"
    DOCUMENTS_DELETE = "documents:delete"

    # Wildcard (super_admin)
    ALL = "*"


class Role(str, Enum):
    """System and organization roles."""

    # System-level
    SUPER_ADMIN = "super_admin"

    # Organization-level
    ORG_ADMIN = "org_admin"
    ORG_EDITOR = "org_editor"
    ORG_VIEWER = "org_viewer"


# Role to permissions mapping
ROLE_PERMISSIONS = {
    Role.SUPER_ADMIN: [Permission.ALL],
    Role.ORG_ADMIN: [
        Permission.ORG_READ,
        Permission.ORG_WRITE,
        Permission.ORG_DELETE,
        Permission.ORG_SETTINGS,
        Permission.MEMBERS_READ,
        Permission.MEMBERS_WRITE,
        Permission.MEMBERS_DELETE,
        Permission.PROPOSALS_READ,
        Permission.PROPOSALS_WRITE,
        Permission.PROPOSALS_DELETE,
        Permission.PROPOSALS_SUBMIT,
        Permission.GRANTS_READ,
        Permission.GRANTS_WRITE,
        Permission.DOCUMENTS_READ,
        Permission.DOCUMENTS_WRITE,
        Permission.DOCUMENTS_DELETE,
    ],
    Role.ORG_EDITOR: [
        Permission.ORG_READ,
        Permission.MEMBERS_READ,
        Permission.PROPOSALS_READ,
        Permission.PROPOSALS_WRITE,
        Permission.GRANTS_READ,
        Permission.DOCUMENTS_READ,
        Permission.DOCUMENTS_WRITE,
    ],
    Role.ORG_VIEWER: [
        Permission.ORG_READ,
        Permission.MEMBERS_READ,
        Permission.PROPOSALS_READ,
        Permission.GRANTS_READ,
        Permission.DOCUMENTS_READ,
    ],
}


def get_db():
    """Get Supabase client."""
    return get_admin_client()


async def get_user_permissions(user_id: str, organization_id: Optional[str] = None) -> list[str]:
    """Get all permissions for a user, optionally scoped to an organization."""
    db = get_db()
    permissions = set()

    # Check system-level roles (super_admin)
    system_roles = db.table("user_system_roles").select(
        "roles(name, permissions)"
    ).eq("user_id", user_id).execute()

    if system_roles.data:
        for sr in system_roles.data:
            if sr.get("roles"):
                role_perms = sr["roles"].get("permissions", [])
                if "*" in role_perms:
                    return ["*"]  # Super admin has all permissions
                permissions.update(role_perms)

    # Check organization-level roles
    if organization_id:
        org_roles = db.table("user_organization_roles").select(
            "roles(name, permissions)"
        ).eq("user_id", user_id).eq(
            "organization_id", organization_id
        ).eq("status", "active").execute()

        if org_roles.data:
            for or_ in org_roles.data:
                if or_.get("roles"):
                    role_perms = or_["roles"].get("permissions", [])
                    permissions.update(role_perms)

    return list(permissions)


async def get_user_role_in_org(user_id: str, organization_id: str) -> Optional[str]:
    """Get the user's role name in a specific organization."""
    db = get_db()

    result = db.table("user_organization_roles").select(
        "roles(name)"
    ).eq("user_id", user_id).eq(
        "organization_id", organization_id
    ).eq("status", "active").execute()

    if result.data and result.data[0].get("roles"):
        return result.data[0]["roles"]["name"]

    return None


async def is_super_admin(user_id: str) -> bool:
    """Check if user is a super admin."""
    db = get_db()

    result = db.table("user_system_roles").select(
        "roles(name)"
    ).eq("user_id", user_id).execute()

    if result.data:
        for sr in result.data:
            if sr.get("roles") and sr["roles"].get("name") == "super_admin":
                return True

    return False


async def user_has_permission(
    user_id: str,
    permission: Permission,
    organization_id: Optional[str] = None,
) -> bool:
    """Check if user has a specific permission."""
    permissions = await get_user_permissions(user_id, organization_id)

    if "*" in permissions:
        return True

    return permission.value in permissions


async def assign_org_role(
    user_id: str,
    organization_id: str,
    role_name: str,
    invited_by: Optional[str] = None,
) -> dict:
    """Assign an organization role to a user."""
    db = get_db()

    # Get role ID
    role_result = db.table("roles").select("id").eq("name", role_name).execute()
    if not role_result.data:
        raise ValueError(f"Role '{role_name}' not found")

    role_id = role_result.data[0]["id"]

    # Check if user already has a role in this org
    existing = db.table("user_organization_roles").select("id").eq(
        "user_id", user_id
    ).eq("organization_id", organization_id).execute()

    if existing.data:
        # Update existing role
        result = db.table("user_organization_roles").update({
            "role_id": role_id,
            "status": "active",
        }).eq("user_id", user_id).eq("organization_id", organization_id).execute()
    else:
        # Create new role assignment
        result = db.table("user_organization_roles").insert({
            "user_id": user_id,
            "organization_id": organization_id,
            "role_id": role_id,
            "invited_by": invited_by,
            "status": "active",
            "accepted_at": "now()",
        }).execute()

    return result.data[0] if result.data else {}


async def remove_org_role(user_id: str, organization_id: str) -> bool:
    """Remove a user's role from an organization."""
    db = get_db()

    result = db.table("user_organization_roles").update({
        "status": "removed"
    }).eq("user_id", user_id).eq("organization_id", organization_id).execute()

    return bool(result.data)


async def get_user_organizations(user_id: str) -> list[dict]:
    """Get all organizations a user belongs to with their roles."""
    db = get_db()

    result = db.table("user_organization_roles").select(
        "organization_id, status, roles(name, display_name), organizations(id, name)"
    ).eq("user_id", user_id).eq("status", "active").execute()

    return result.data if result.data else []


# ============================================================================
# FASTAPI DEPENDENCIES
# ============================================================================

def require_permission(permission: Permission):
    """Dependency factory that requires a specific permission.

    Usage:
        @router.get("/", dependencies=[Depends(require_permission(Permission.ORG_READ))])
        async def list_items():
            ...
    """

    async def permission_checker(
        user: dict = Depends(get_current_user_with_org),
    ):
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        org_id = user.get("current_organization_id")
        has_perm = await user_has_permission(user["id"], permission, org_id)

        if not has_perm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value}",
            )

        return user

    return permission_checker


def require_role(role: Role):
    """Dependency factory that requires a specific role.

    Usage:
        @router.post("/", dependencies=[Depends(require_role(Role.ORG_ADMIN))])
        async def admin_action():
            ...
    """

    async def role_checker(
        user: dict = Depends(get_current_user_with_org),
    ):
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        # Super admin bypasses role checks
        if await is_super_admin(user["id"]):
            return user

        org_id = user.get("current_organization_id")
        if not org_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization context required",
            )

        user_role = await get_user_role_in_org(user["id"], org_id)

        if user_role != role.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role required: {role.value}",
            )

        return user

    return role_checker


def require_super_admin():
    """Dependency that requires super admin role."""

    async def super_admin_checker(
        user: dict = Depends(get_current_user_with_org),
    ):
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        if not await is_super_admin(user["id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Super admin access required",
            )

        return user

    return super_admin_checker


# Import here to avoid circular imports
from instagrants.api.routes.auth import decode_token

security = HTTPBearer(auto_error=False)


async def get_current_user_with_org(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[dict]:
    """Get current user with organization context.

    This is similar to require_auth but includes organization role info.
    """
    if not credentials:
        return None

    token = credentials.credentials
    payload = decode_token(token)

    if not payload:
        return None

    user_id = payload.get("user_id")
    if not user_id:
        return None

    db = get_db()
    result = db.table("users").select("*").eq("id", user_id).execute()

    if not result.data:
        return None

    user = result.data[0]

    # Add organization context
    org_id = user.get("organization_id")
    if org_id:
        user["current_organization_id"] = org_id
        user["current_role"] = await get_user_role_in_org(user_id, org_id)

    # Check if super admin
    user["is_super_admin"] = await is_super_admin(user_id)

    return user
