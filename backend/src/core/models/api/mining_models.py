from typing import Any

from pydantic import BaseModel, Field

from ..common_models import BaseFileRequest


class MiningRequest(BaseFileRequest):
    """
    Mining request base class
    """

    algorithm_to_use: str = Field(..., description="Algorithm to use for mining")
    min_support: float = Field(
        default=0.5, description="Minimum support threshold for mining"
    )


class MiningResponse(BaseModel):
    """
    Mining response base class
    """

    success: bool
    message: str
    mined_file_path: str
    statistics: dict[str, Any] | None = None
    sample_data: list[Any] | None = None


class SequentialMiningRequest(MiningRequest):
    sequences_column: str | None = Field(
        default=None, description="Name of the column containing sequences"
    )


class SequentialMiningResponse(MiningResponse):
    pass


class TransactionalMiningRequest(MiningRequest):
    transactions_column: str | None = Field(
        default=None, description="Name of the column containing transactions"
    )


class TransactionalMiningResponse(MiningResponse):
    pass
