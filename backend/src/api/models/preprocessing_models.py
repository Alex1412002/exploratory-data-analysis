from pydantic import BaseModel, Field


class CleanRequest(BaseModel):
    """
    Clean request
    """

    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="File path in the bucket")
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    format_type: str = Field(
        default="auto", description="File format: 'csv', 'transaction', 'basket'"
    )
    min_length: int = Field(default=1, description="Minimal length")
    remove_duplicates: bool = Field(
        default=True, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(default=True, description="Delete missing values")
    normalize_names: bool = Field(default=True, description="Normalize items names")


class CleanResponse(BaseModel):
    """
    Clean response
    """

    success: bool
    message: str
    cleaned_file_path: str
    statistics: dict
    sample_data: dict


class BinarizeRequest(BaseModel):
    """
    Binarize request
    """

    bucket_name: str = Field(..., description="MinIO bucket name")
    cleaned_file_path: str = Field(
        ..., description="File path of cleaned dataset in the bucket"
    )
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    format_type: str = Field(
        default="auto", description="File format: 'csv', 'transaction', 'basket'"
    )
    transaction_column: str = Field(
        ..., description="Column name of the transaction ID"
    )
    item_columns: list[str] = Field(
        ..., description="List of all columns containing items"
    )


class BinarizeResponse(BaseModel):
    """
    Binarize response
    """

    success: bool
    message: str
    binarized_file_path: str
    statistics: dict
    sample_data: dict


class PreprocessRequest(BaseModel):
    """
    Preprocessing request
    """

    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="File path in the bucket")
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    format_type: str = Field(
        default="auto", description="File format: 'csv', 'transaction', 'basket'"
    )
    min_length: int = Field(default=1, description="Minimal length")
    remove_duplicates: bool = Field(
        default=True, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(default=True, description="Delete missing values")
    normalize_names: bool = Field(default=True, description="Normalize items names")

    transaction_column: str = Field(
        ..., description="Column containing the transaction id"
    )
    position_column: str = Field(
        ..., description="Column to get items positions for sequentiel dataset"
    )
    item_columns: list[str] = Field(..., description="Columns containing items/events")


class PreprocessResponse(BaseModel):
    """
    Response after preprocessing
    """

    success: bool
    message: str
    preprocessed_file_path: str
    statistics: dict
    sample_transactions: list
