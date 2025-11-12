from pydantic import BaseModel, Field


class PreprocessingRequest(BaseModel):
    """
    Preprocessing request base class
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


class PreprocessingResponse(BaseModel):
    """
    Preprocessing response base class
    """

    success: bool
    message: str
    statistics: dict
    sample_data: list


class CleanRequest(PreprocessingRequest):
    """
    Clean request
    """

    min_length: int = Field(default=1, description="Minimal length")
    remove_duplicates: bool = Field(
        default=True, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(default=True, description="Delete missing values")
    normalize_names: bool = Field(default=True, description="Normalize items names")


class CleanResponse(PreprocessingResponse):
    """
    Clean response
    """

    cleaned_file_path: str


class BinarizeRequest(PreprocessingRequest):
    """
    Binarize request
    """

    transaction_column: str = Field(
        ..., description="Column name of the transaction ID"
    )
    item_columns: list[str] = Field(
        ..., description="List of all columns containing items"
    )


class BinarizeResponse(PreprocessingResponse):
    """
    Binarize response
    """

    binarized_file_path: str


class AggregateRequest(PreprocessingRequest):
    """
    Aggregate request
    """

    group_by_column: str = Field(default="transaction_id", description="Column name to group by (transaction_id or user_id)")
    item_column: str = Field(default="item", description="Column containing items")
    order_by_column: str = Field(
        default=None, description="Column to order by (for sequential data)"
    )


class AggregateResponse(PreprocessingResponse):
    """
    Aggregate response
    """

    aggregated_file_path: str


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
