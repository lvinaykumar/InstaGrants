"""Document management API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends, UploadFile, File, Form
from fastapi.responses import StreamingResponse
import io

from instagrants.api.routes.auth import require_auth
from instagrants.db.client import get_admin_client
from instagrants.storage.service import (
    get_storage_service,
    DocumentType,
    ALLOWED_MIME_TYPES,
    MAX_FILE_SIZE,
)
from instagrants.subscriptions import (
    get_subscription_service,
    LimitType,
    track_storage_usage,
)

router = APIRouter()


def get_db():
    """Get Supabase client."""
    return get_admin_client()


@router.get("/types")
async def list_document_types():
    """List all available document types."""
    return {
        "types": [
            {
                "value": dt.value,
                "name": dt.name.replace("_", " ").title(),
            }
            for dt in DocumentType
        ],
        "allowed_mime_types": list(ALLOWED_MIME_TYPES.keys()),
        "max_file_size_bytes": MAX_FILE_SIZE,
        "max_file_size_mb": MAX_FILE_SIZE // 1024 // 1024,
    }


@router.get("/")
async def list_documents(
    organization_id: UUID = Query(..., description="Organization ID"),
    document_type: Optional[str] = Query(None, description="Filter by document type"),
    user: dict = Depends(require_auth),
):
    """List documents for an organization."""
    # Verify user has access to organization
    if str(user.get("organization_id")) != str(organization_id):
        # Check if user is super admin or has access to this org
        db = get_db()
        access = db.table("user_organization_roles").select("id").eq(
            "user_id", user["id"]
        ).eq("organization_id", str(organization_id)).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this organization",
            )

    storage = get_storage_service()
    doc_type = DocumentType(document_type) if document_type else None

    documents = await storage.get_organization_documents(
        str(organization_id),
        doc_type,
    )

    return {
        "organization_id": str(organization_id),
        "count": len(documents),
        "documents": documents,
    }


@router.post("/upload")
async def upload_document(
    organization_id: str = Form(...),
    document_type: str = Form(...),
    description: Optional[str] = Form(None),
    file: UploadFile = File(...),
    user: dict = Depends(require_auth),
):
    """Upload a document to an organization.

    Form fields:
    - organization_id: UUID of the organization
    - document_type: Type of document (see /types)
    - description: Optional description
    - file: The file to upload
    """
    # Verify user has access to organization
    if str(user.get("organization_id")) != organization_id:
        db = get_db()
        access = db.table("user_organization_roles").select(
            "roles(permissions)"
        ).eq("user_id", user["id"]).eq(
            "organization_id", organization_id
        ).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this organization",
            )

        # Check write permission
        if access.data:
            permissions = access.data[0].get("roles", {}).get("permissions", [])
            if "documents:write" not in permissions and "*" not in permissions:
                raise HTTPException(
                    status_code=403,
                    detail="You don't have permission to upload documents",
                )

    # Validate document type
    try:
        doc_type = DocumentType(document_type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type: {document_type}",
        )

    # Validate MIME type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed: {file.content_type}. Allowed: {list(ALLOWED_MIME_TYPES.keys())}",
        )

    # Read file data
    file_data = await file.read()

    # Validate file size
    if len(file_data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // 1024 // 1024}MB",
        )

    # Check storage limit before upload
    sub_service = get_subscription_service()
    allowed, message = await sub_service.check_limit(
        organization_id, LimitType.STORAGE, len(file_data)
    )
    if not allowed:
        raise HTTPException(
            status_code=402,
            detail={
                "error": "storage_limit_exceeded",
                "message": message,
                "upgrade_url": "/settings/billing",
            },
        )

    # Upload
    storage = get_storage_service()

    try:
        document = await storage.upload_document(
            organization_id=organization_id,
            document_type=doc_type,
            filename=file.filename or "unnamed",
            file_data=file_data,
            mime_type=file.content_type,
            uploaded_by=user["id"],
            description=description,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Track storage usage after successful upload
    await track_storage_usage(organization_id, len(file_data))

    return {
        "message": "Document uploaded successfully",
        "document": document,
    }


@router.get("/{document_id}")
async def get_document(
    document_id: UUID,
    user: dict = Depends(require_auth),
):
    """Get document metadata by ID."""
    storage = get_storage_service()
    document = await storage.get_document(str(document_id))

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Verify access
    org_id = document.get("organization_id")
    if str(user.get("organization_id")) != org_id:
        db = get_db()
        access = db.table("user_organization_roles").select("id").eq(
            "user_id", user["id"]
        ).eq("organization_id", org_id).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this document",
            )

    return document


@router.get("/{document_id}/download")
async def download_document(
    document_id: UUID,
    user: dict = Depends(require_auth),
):
    """Download a document by ID."""
    storage = get_storage_service()

    # First get metadata to check access
    document = await storage.get_document(str(document_id))

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Verify access
    org_id = document.get("organization_id")
    if str(user.get("organization_id")) != org_id:
        db = get_db()
        access = db.table("user_organization_roles").select("id").eq(
            "user_id", user["id"]
        ).eq("organization_id", org_id).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this document",
            )

    try:
        file_data, metadata = await storage.download_document(str(document_id))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Return file as streaming response
    return StreamingResponse(
        io.BytesIO(file_data),
        media_type=metadata.get("mime_type", "application/octet-stream"),
        headers={
            "Content-Disposition": f"attachment; filename=\"{metadata.get('file_name', 'document')}\""
        },
    )


@router.get("/{document_id}/signed-url")
async def get_signed_url(
    document_id: UUID,
    expires_in: int = Query(3600, ge=60, le=86400, description="URL expiration in seconds"),
    user: dict = Depends(require_auth),
):
    """Get a signed URL for temporary access to a document.

    The URL will expire after the specified time (default 1 hour, max 24 hours).
    """
    storage = get_storage_service()

    # First get metadata to check access
    document = await storage.get_document(str(document_id))

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Verify access
    org_id = document.get("organization_id")
    if str(user.get("organization_id")) != org_id:
        db = get_db()
        access = db.table("user_organization_roles").select("id").eq(
            "user_id", user["id"]
        ).eq("organization_id", org_id).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this document",
            )

    try:
        signed_url = await storage.get_signed_url(str(document_id), expires_in)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "document_id": str(document_id),
        "signed_url": signed_url,
        "expires_in_seconds": expires_in,
    }


@router.delete("/{document_id}")
async def delete_document(
    document_id: UUID,
    user: dict = Depends(require_auth),
):
    """Delete a document by ID."""
    storage = get_storage_service()

    # First get metadata to check access
    document = await storage.get_document(str(document_id))

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Verify access with delete permission
    org_id = document.get("organization_id")
    if str(user.get("organization_id")) != org_id:
        db = get_db()
        access = db.table("user_organization_roles").select(
            "roles(permissions)"
        ).eq("user_id", user["id"]).eq(
            "organization_id", org_id
        ).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(
                status_code=403,
                detail="Access denied to this document",
            )

        # Check delete permission
        if access.data:
            permissions = access.data[0].get("roles", {}).get("permissions", [])
            if "documents:delete" not in permissions and "*" not in permissions:
                raise HTTPException(
                    status_code=403,
                    detail="You don't have permission to delete documents",
                )

    # Get file size before deleting for usage tracking
    file_size = document.get("file_size", 0)

    success = await storage.delete_document(str(document_id))

    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete document")

    # Decrement storage usage after successful delete
    if file_size and org_id:
        await track_storage_usage(org_id, -file_size)

    return {"message": "Document deleted successfully"}
