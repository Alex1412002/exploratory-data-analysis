from pydantic import BaseModel, Field


class BaseFileRequest(BaseModel):
    """
    Base request containing file requirements
    """

    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="File path in the bucket")
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    file_type: str = Field(
        default="auto", description="File type: txt, 'csv' or 'json'"
    )
