from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int | None
    property_id: int | None
    document_type: str
    original_name: str
    mime_type: str
    size_bytes: int
    checksum: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentDownloadResponse(BaseModel):
    download_url: str
    expires_in_seconds: int