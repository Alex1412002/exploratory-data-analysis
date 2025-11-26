from pydantic import BaseModel, Field

from .base import BaseFileRequest


class MiningRequest(BaseFileRequest):
    """
    Mining request base class
    """

    min_support: float = Field(
        default=0.5, description="Minimum support threshold for mining"
    )


class SequentialMiningRequest(MiningRequest):
    pass


class SequentialMiningResponse(BaseModel):
    success: bool
    message: str
    mined_file_path: str
    statistics: dict
    sample_data: list


class TransactionalMiningRequest(MiningRequest):
    pass


class TransactionalMiningResponse(BaseModel):
    success: bool
    message: str
    mined_file_path: str
    statistics: dict
    sample_data: list
