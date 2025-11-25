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


class PreprocessingRequest(BaseFileRequest):
    """
    Preprocessing request base class
    """

    transaction_column: str | None = Field(
        default=None, description="Column containing transaction id"
    )
    sequence_column: str | None = Field(
        default=None, description="Column containing sequence id"
    )
    sequence_position_column: str | None = Field(
        default=None, description="Column containing sequence position"
    )
    items_columns: list[str] = Field(default=[], description="Columns containing items")


class PreprocessingResponse(BaseModel):
    """
    Preprocessing response base class
    """

    success: bool
    message: str
    statistics: dict | None
    sample_data: list | None


class CleanRequest(PreprocessingRequest):
    """
    Clean request
    """

    min_length: int = Field(default=1, description="Minimal length")
    remove_duplicates: bool = Field(
        default=False, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(default=False, description="Delete missing values")
    normalize_names: bool = Field(default=False, description="Normalize items names")


class CleanResponse(PreprocessingResponse):
    """
    Clean response
    """

    cleaned_file_path: str


class BinarizeRequest(PreprocessingRequest):
    """
    Binarize request
    """


class BinarizeResponse(PreprocessingResponse):
    """
    Binarize response
    """

    binarized_file_path: str


class AggregateRequest(PreprocessingRequest):
    """
    Aggregate request
    """


class AggregateResponse(PreprocessingResponse):
    """
    Aggregate response
    """

    aggregated_file_path: str


class EncodeRequest(BaseFileRequest):
    """
    Encode request
    """


class EncodeResponse(PreprocessingResponse):
    """
    Encode response
    """

    encoded_file_path: str
