from pydantic import BaseModel, Field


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
    min_length: int = Field(default=1, description="Transactions minimal length")
    remove_duplicates: bool = Field(
        default=True, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(default=True, description="Delete missing values")
    normalize_names: bool = Field(default=True, description="Normalize items names")

    group_by_columns: list[str] = Field(
        ...,
        description="Columns to group by (e.g. ['ClientID', 'Date'] or ['UserID'])",
    )
    item_column: str = Field(..., description="Columns containing items/events")
    timestamp_column: str | None = Field(
        default=None, description="Timestamp column (sequential)"
    )

    binarize: bool = Field(
        default=False, description="Binarize numerical columns (transactionnal)"
    )
    numerical_columns: list[str] | None = Field(
        default=None, description="Numerical columns to binarize"
    )
    max_sequence_length: int | None = Field(
        default=None, description="Sequences max length (sequential)"
    )
    min_length: int = Field(
        default=1, description="Minimal length (transactional/sequential)"
    )


class PreprocessResponse(BaseModel):
    """
    Response after preprocessing
    """

    success: bool
    message: str
    preprocessed_file_path: str
    statistics: dict
    sample_transactions: list
