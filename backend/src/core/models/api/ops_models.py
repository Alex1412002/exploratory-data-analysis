from pydantic import BaseModel, Field

from ..common_models import BaseFileRequest


class OutputPatternSamplingRequest(BaseFileRequest):
    """
    Output pattern sampling request base class
    """

    k: int = Field(..., description="Number of patterns to sample")
    m: int = Field(
        default=1,
        description="This is the size of the pattern (items number): {1, max_transaction_length}",
    )
    algorithm_to_use: str = Field(
        ..., description="Algorithm to use for output pattern sampling"
    )


class OutputPatternSamplingResponse(BaseModel):
    """
    Output pattern sampling response base class
    """

    success: bool
    message: str
    sampled_file_path: str
    statistics: dict
    sample_data: list


class TransactionalOutputPatternSamplingRequest(OutputPatternSamplingRequest):
    mu: int | None = Field(
        default=None,
        description="Maximum norm for range-based utilities (or exact norm for u_exact_l)",
    )
    alpha: float | None = Field(
        default=None, description="Decay parameter for decay-based utilities"
    )
    u_norm: str = Field(
        ...,
        description="Norm-based utility function: {u_leq_M, u_geq_mu, u_decay, u_square, u_area_decay, u_freq_area_decay, u_exact_l}",
    )
    transactions_column: str | None = Field(
        default=None, description="Name of the column containing transactions"
    )


class TransactionalOutputPatternSamplingResponse(OutputPatternSamplingResponse):
    pass


class SequentialOutputPatternSamplingRequest(OutputPatternSamplingRequest):
    M: int | None = Field(
        default=None, description="Maximum norm for rangeèbased utilities"
    )
    sequences_column: str | None = Field(
        default=None, description="Name of the column containing sequences"
    )


class SequentialOutputPatternSamplingResponse(OutputPatternSamplingResponse):
    pass
