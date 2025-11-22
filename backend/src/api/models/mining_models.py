from pydantic import BaseModel, Field


class MiningRequest(BaseModel):
    """
    Mining request base class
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
    algorithm_to_use: str = Field(..., description="Algorithm to use for mining")
    min_support: float = Field(
        default=0.5, description="Minimum support threshold for mining"
    )


class SequentialMiningRequest(MiningRequest):
    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="File path in the bucket")
    data_type: str = Field(
        ...,
        description="Data type: 'transactional' or 'sequential'",
    )
    format_type: str = Field(
        default="auto", description="File format: 'csv', 'transaction', 'basket'"
    )
    algorithm_to_use: str = Field(..., description="Algorithm to use for mining")
    min_support: float = Field(
        default=0.5, description="Minimum support threshold for mining"
    )


class SequentialMiningResponse(BaseModel):
    success: bool
    message: str
    mined_file_path: str


class TransactionalMiningRequest(MiningRequest):
    pass


class TransactionalMiningResponse(BaseModel):
    success: bool
    message: str
    mined_file_path: str
