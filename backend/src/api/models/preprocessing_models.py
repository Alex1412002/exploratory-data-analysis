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
    file_type: str = Field(default="auto", description="File type: 'csv' or 'json'")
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

    # format_type: str = Field(
    #     default="auto", description="Dataframe format: 'tabular' or 'raw'"
    # )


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

    # binarize_categorical: bool = Field(
    #     default=False, description="Binarize categorical columns for transactional data"
    # )
    # categorical_columns: list[str] | None = Field(
    #     default=None,
    #     description="List of categorical columns to binarize (auto-detect if None)",
    # )
    # transaction_column: str = Field(
    #     ..., description="Column name of the transaction ID"
    # )
    # item_columns: list[str] = Field(
    #     ..., description="List of all columns containing items"
    # )


class BinarizeResponse(PreprocessingResponse):
    """
    Binarize response
    """

    binarized_file_path: str


class AggregateRequest(PreprocessingRequest):
    """
    Aggregate request
    """

    # group_by_column: str = Field(
    #     default="transaction_id",
    #     description="Column name to group by (transaction_id or user_id)",
    # )
    # item_column: str = Field(default="item", description="Column containing items")
    # order_by_column: str = Field(
    #     default=None, description="Column to order by (for sequential data)"
    # )


class AggregateResponse(PreprocessingResponse):
    """
    Aggregate response
    """

    aggregated_file_path: str


# class PreprocessRequest(BaseModel):
#     """
#     Preprocessing request
#     """
#
#     bucket_name: str = Field(..., description="MinIO bucket name")
#     file_path: str = Field(..., description="File path in the bucket")
#     data_type: str = Field(
#         default="transactional",
#         description="Data type: 'transactional' or 'sequential'",
#     )
#     format_type: str = Field(
#         default="auto",
#         description="File format: 'csv', 'transaction', 'basket', 'raw_transaction', 'raw_sequential'",
#     )
#     min_length: int = Field(default=1, description="Minimal length")
#     remove_duplicates: bool = Field(
#         default=True, description="Delete duplicata in transactions"
#     )
#     remove_missing: bool = Field(default=True, description="Delete missing values")
#     normalize_names: bool = Field(default=True, description="Normalize items names")
#
#     binarize_categorical: bool = Field(
#         default=False, description="Binarize categorical columns for transactional data"
#     )
#     categorical_columns: list[str] | None = Field(
#         default=None,
#         description="List of categorical columns to binarize (auto-detect if None)",
#     )
#
#     sequence_column: str | None = Field(
#         default=None, description="Column name for sequence ID (auto-detect if None)"
#     )
#     timestamp_column: str | None = Field(
#         default=None,
#         description="Column to group items into itemsets for sequential data",
#     )
#     order_column: str | None = Field(
#         default=None, description="Column to order items for sequential data"
#     )
#
#
# class PreprocessResponse(BaseModel):
#     """
#     Response after preprocessing
#     """
#
#     success: bool
#     message: str
#     preprocessed_file_path: str
#     statistics: dict
#     sample_transactions: list
#
