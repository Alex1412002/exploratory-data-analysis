from pydantic import BaseModel, Field


class OutputPatternSamplingRequest(BaseModel):
    """
    Output pattern sampling request base class
    """

    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="File path in the bucket")
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    file_type: str = Field(default="auto", description="File format: 'csv', 'json'")
    algorithm_to_use: str = Field(
        ..., description="Algorithm to use for the output pattern sampling"
    )
    k: int = Field(..., description="Number of patterns to sample")
    m: int = Field(
        default=1,
        description="This is the size of the pattern (items number): {1, max_transaction_length}",
    )


class OutputPatternSamplingResponse(BaseModel):
    success: bool
    message: str
    mined_file_path: str
    statistics: dict
    sample_data: list


class GenericDirectPatternSamplingRequest(OutputPatternSamplingRequest):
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
