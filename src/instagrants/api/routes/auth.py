"""Authentication API routes."""

from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import bcrypt
from pydantic import BaseModel, EmailStr

from instagrants.config import get_settings
from instagrants.db.client import get_admin_client

router = APIRouter()
settings = get_settings()

# JWT settings
SECRET_KEY = settings.openai_api_key[:32] if settings.openai_api_key else "instagrants-secret-key-change-me"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Security
security = HTTPBearer(auto_error=False)


def get_db():
    """Get Supabase client for database operations."""
    return get_admin_client()


class SignUpRequest(BaseModel):
    """Sign up request model."""
    email: EmailStr
    password: str
    name: Optional[str] = None
    organization_name: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request model."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict


class UserResponse(BaseModel):
    """User response model."""
    id: str
    email: str
    name: Optional[str]
    organization_id: Optional[str]
    role: str
    created_at: str


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[dict]:
    """Get the current authenticated user."""
    if not credentials:
        return None

    token = credentials.credentials
    payload = decode_token(token)

    if not payload:
        return None

    user_id = payload.get("user_id")
    if not user_id:
        return None

    # Fetch user from Supabase
    db = get_db()
    result = db.table("users").select("*").eq("id", user_id).execute()

    if not result.data:
        return None

    return result.data[0]


async def require_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """Require authentication - raises 401 if not authenticated."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch user from Supabase
    db = get_db()
    result = db.table("users").select("*").eq("id", user_id).execute()

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return result.data[0]


@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignUpRequest):
    """Create a new user account.

    If organization_name is provided:
    - Creates a new organization
    - Assigns the user as org_admin (first user is always admin)
    """
    db = get_db()

    # Check if user already exists
    existing = db.table("users").select("id").eq("email", request.email).execute()
    if existing.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Validate password
    if len(request.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters",
        )

    org_id = None
    user_role = "user"

    # Create organization if name provided
    if request.organization_name:
        org_result = db.table("organizations").insert({
            "name": request.organization_name,
        }).execute()
        if org_result.data:
            org_id = org_result.data[0]["id"]
            user_role = "org_admin"  # First user becomes admin

    # Create user in Supabase
    user_data = {
        "email": request.email,
        "name": request.name,
        "password_hash": get_password_hash(request.password),
        "organization_id": org_id,
        "role": user_role,
    }

    result = db.table("users").insert(user_data).execute()

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user",
        )

    user = result.data[0]
    user_id = user["id"]

    # Assign organization role if org was created
    if org_id:
        # Get org_admin role ID
        role_result = db.table("roles").select("id").eq("name", "org_admin").execute()
        if role_result.data:
            role_id = role_result.data[0]["id"]
            # Create user_organization_roles entry
            db.table("user_organization_roles").insert({
                "user_id": user_id,
                "organization_id": org_id,
                "role_id": role_id,
                "status": "active",
                "accepted_at": datetime.now(timezone.utc).isoformat(),
            }).execute()

    # Create access token
    access_token = create_access_token(
        data={"sub": request.email, "user_id": user_id},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return TokenResponse(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user={
            "id": user_id,
            "email": request.email,
            "name": request.name,
            "organization_id": org_id,
            "role": user_role,
        },
    )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Login with email and password."""
    db = get_db()

    # Check if user exists
    result = db.table("users").select("*").eq("email", request.email).execute()
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user = result.data[0]

    # Verify password
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Update last login
    db.table("users").update({"last_login_at": datetime.now(timezone.utc).isoformat()}).eq("id", user["id"]).execute()

    # Create access token
    access_token = create_access_token(
        data={"sub": request.email, "user_id": user["id"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return TokenResponse(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user={
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "organization_id": user["organization_id"],
            "role": user["role"],
        },
    )


@router.get("/me", response_model=UserResponse)
async def get_me(user: dict = Depends(require_auth)):
    """Get current user profile."""
    return UserResponse(
        id=user["id"],
        email=user["email"],
        name=user["name"],
        organization_id=user["organization_id"],
        role=user["role"],
        created_at=user["created_at"],
    )


@router.post("/logout")
async def logout(user: dict = Depends(require_auth)):
    """Logout (client should discard token)."""
    return {"message": "Logged out successfully"}


@router.get("/users")
async def list_users():
    """List all registered users (for testing)."""
    db = get_db()
    result = db.table("users").select("id, email, name, organization_id, created_at").execute()

    return {
        "count": len(result.data) if result.data else 0,
        "users": result.data if result.data else [],
    }
