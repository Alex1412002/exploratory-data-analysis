from pydantic import BaseModel, Field

from .base import BaseFileRequest


class OutputPatternSamplingRequest(BaseFileRequest):
    """
    Output pattern sampling request base class
    """

    k: int = Field(..., description="Number of patterns to sample")
    m: int = Field(
        default=1,
        description="This is the size of the pattern (items number): {1, max_transaction_length}",
    )


class OutputPatternSamplingResponse(BaseModel):
    success: bool
    message: str
    sampled_file_path: str
    statistics: dict
    sample_data: list


class GenericDirectPatternSamplingRequest(OutputPatternSamplingRequest):
    mu: int | None = Field(
        ..., description="Maximum norm (or exact norm for u_exact_l)"
    )
    alpha: float | None = Field(
        ..., description="Decay parameter for decay-based utilities"
    )
    u_norm: str = Field(
        ...,
        description="Norm-based utility function: {u_leq_M, u_geq_mu, u_decay, u_square, u_area_decay, u_freq_area_decay, u_exact_l}",
    )


class GenericDirectPatternSamplingResponse(OutputPatternSamplingResponse):
    pass


class TwoStepSamplingRequest(OutputPatternSamplingRequest):
    interest: str = Field(
        ..., description="Primary interest measure: {support, utility, custom}"
    )


class TwoStepSamplingResponse(OutputPatternSamplingResponse):
    pass


class TPSamplingRequest(OutputPatternSamplingRequest):
    u_norm: str = Field(
        ...,
        description="Norm-based utility function: {u_leq_M, u_geq_mu, u_decay, u_square, u_area_decay, u_freq_area_decay, u_exact_l}",
    )


class TPSamplingResponse(OutputPatternSamplingResponse):
    pass
