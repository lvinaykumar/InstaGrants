"""Storage service for document management using Supabase Storage.

Storage Buckets:
- org-documents: Organization documents (IRS letters, bylaws, financials)
- proposal-attachments: Proposal supporting documents
- exports: Generated exports (PDFs, DOCX)

Path Format: {organization_id}/{document_type}/{uuid}_{filename}
"""

import hashlib
from enum import Enum
from typing import Optional, BinaryIO
from uuid import uuid4

from instagrants.db.client import get_admin_client
from instagrants.config import get_settings


# Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_MIME_TYPES = {
    # Documents
    "application/pdf": ".pdf",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/vnd.ms-excel": ".xls",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "text/plain": ".txt",
    "text/csv": ".csv",
    # Images
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    # Archives (for bulk uploads)
    "application/zip": ".zip",
}


class DocumentType(str, Enum):
    """Types of documents that can be uploaded."""

    IRS_DETERMINATION = "irs_determination"
    BYLAWS = "bylaws"
    ARTICLES_OF_INCORPORATION = "articles_of_incorporation"
    ANNUAL_REPORT = "annual_report"
    FINANCIAL_AUDIT = "financial_audit"
    FINANCIAL_STATEMENTS = "financial_statements"
    BOARD_ROSTER = "board_roster"
    ORGANIZATIONAL_CHART = "organizational_chart"
    STRATEGIC_PLAN = "strategic_plan"
    PROGRAM_DESCRIPTION = "program_description"
    LOGIC_MODEL = "logic_model"
    EVALUATION_REPORT = "evaluation_report"
    SUPPORT_LETTER = "support_letter"
    MOU = "mou"
    PARTNERSHIP_AGREEMENT = "partnership_agreement"
    OTHER = "other"


class StorageBucket(str, Enum):
    """Available storage buckets."""

    ORG_DOCUMENTS = "org-documents"
    PROPOSAL_ATTACHMENTS = "proposal-attachments"
    EXPORTS = "exports"


class StorageService:
    """Service for managing file uploads to Supabase Storage."""

    def __init__(self):
        self.settings = get_settings()
        self._client = None

    @property
    def client(self):
        """Get Supabase client (lazy initialization)."""
        if self._client is None:
            self._client = get_admin_client()
        return self._client

    @property
    def storage(self):
        """Get Supabase storage client."""
        return self.client.storage

    def _generate_storage_path(
        self,
        organization_id: str,
        document_type: str,
        filename: str,
    ) -> str:
        """Generate a unique storage path for a file."""
        # Sanitize filename
        safe_filename = filename.replace(" ", "_").replace("/", "_")
        # Add UUID prefix to ensure uniqueness
        unique_filename = f"{uuid4().hex[:8]}_{safe_filename}"
        return f"{organization_id}/{document_type}/{unique_filename}"

    def _calculate_checksum(self, file_data: bytes) -> str:
        """Calculate SHA-256 checksum of file data."""
        return hashlib.sha256(file_data).hexdigest()

    async def upload_document(
        self,
        organization_id: str,
        document_type: DocumentType,
        filename: str,
        file_data: bytes,
        mime_type: str,
        uploaded_by: str,
        description: Optional[str] = None,
    ) -> dict:
        """Upload a document to organization storage.

        Args:
            organization_id: Organization UUID
            document_type: Type of document
            filename: Original filename
            file_data: File contents as bytes
            mime_type: MIME type of the file
            uploaded_by: User ID who uploaded
            description: Optional description

        Returns:
            Document metadata dict
        """
        # Validate file size
        if len(file_data) > MAX_FILE_SIZE:
            raise ValueError(f"File too large. Maximum size is {MAX_FILE_SIZE // 1024 // 1024}MB")

        # Validate MIME type
        if mime_type not in ALLOWED_MIME_TYPES:
            raise ValueError(f"File type not allowed: {mime_type}")

        # Generate storage path
        storage_path = self._generate_storage_path(
            organization_id,
            document_type.value,
            filename,
        )

        # Calculate checksum
        checksum = self._calculate_checksum(file_data)

        # Upload to Supabase Storage
        bucket = StorageBucket.ORG_DOCUMENTS.value

        try:
            result = self.storage.from_(bucket).upload(
                storage_path,
                file_data,
                file_options={"content-type": mime_type},
            )
        except Exception as e:
            raise RuntimeError(f"Failed to upload file: {str(e)}")

        # Get public URL (if bucket is public)
        public_url = self.storage.from_(bucket).get_public_url(storage_path)

        # Save metadata to database
        doc_data = {
            "organization_id": organization_id,
            "uploaded_by": uploaded_by,
            "document_type": document_type.value,
            "file_name": filename,
            "file_path": storage_path,  # Legacy field
            "storage_bucket": bucket,
            "storage_path": storage_path,
            "file_size": len(file_data),
            "mime_type": mime_type,
            "checksum": checksum,
            "public_url": public_url if public_url else None,
        }

        db_result = self.client.table("documents").insert(doc_data).execute()

        if not db_result.data:
            # Rollback: delete uploaded file
            self.storage.from_(bucket).remove([storage_path])
            raise RuntimeError("Failed to save document metadata")

        return db_result.data[0]

    async def get_document(self, document_id: str) -> Optional[dict]:
        """Get document metadata by ID."""
        result = self.client.table("documents").select("*").eq("id", document_id).execute()
        return result.data[0] if result.data else None

    async def get_organization_documents(
        self,
        organization_id: str,
        document_type: Optional[DocumentType] = None,
    ) -> list[dict]:
        """Get all documents for an organization."""
        query = self.client.table("documents").select("*").eq(
            "organization_id", organization_id
        )

        if document_type:
            query = query.eq("document_type", document_type.value)

        result = query.order("created_at", desc=True).execute()
        return result.data if result.data else []

    async def download_document(self, document_id: str) -> tuple[bytes, dict]:
        """Download a document by ID.

        Returns:
            Tuple of (file_data, metadata)
        """
        # Get metadata
        doc = await self.get_document(document_id)
        if not doc:
            raise ValueError("Document not found")

        bucket = doc.get("storage_bucket", StorageBucket.ORG_DOCUMENTS.value)
        storage_path = doc.get("storage_path") or doc.get("file_path")

        if not storage_path:
            raise ValueError("Document has no storage path")

        # Download from storage
        try:
            file_data = self.storage.from_(bucket).download(storage_path)
            return file_data, doc
        except Exception as e:
            raise RuntimeError(f"Failed to download file: {str(e)}")

    async def delete_document(self, document_id: str) -> bool:
        """Delete a document by ID."""
        # Get metadata first
        doc = await self.get_document(document_id)
        if not doc:
            return False

        bucket = doc.get("storage_bucket", StorageBucket.ORG_DOCUMENTS.value)
        storage_path = doc.get("storage_path") or doc.get("file_path")

        # Delete from storage
        if storage_path:
            try:
                self.storage.from_(bucket).remove([storage_path])
            except Exception:
                pass  # File might not exist

        # Delete metadata
        self.client.table("documents").delete().eq("id", document_id).execute()

        return True

    async def get_signed_url(
        self,
        document_id: str,
        expires_in: int = 3600,
    ) -> str:
        """Get a signed URL for temporary access to a document.

        Args:
            document_id: Document UUID
            expires_in: URL expiration in seconds (default 1 hour)

        Returns:
            Signed URL string
        """
        doc = await self.get_document(document_id)
        if not doc:
            raise ValueError("Document not found")

        bucket = doc.get("storage_bucket", StorageBucket.ORG_DOCUMENTS.value)
        storage_path = doc.get("storage_path") or doc.get("file_path")

        if not storage_path:
            raise ValueError("Document has no storage path")

        result = self.storage.from_(bucket).create_signed_url(
            storage_path,
            expires_in,
        )

        return result.get("signedURL") or result.get("signedUrl", "")


# Global service instance
_storage_service: Optional[StorageService] = None


def get_storage_service() -> StorageService:
    """Get the global storage service instance."""
    global _storage_service
    if _storage_service is None:
        _storage_service = StorageService()
    return _storage_service
