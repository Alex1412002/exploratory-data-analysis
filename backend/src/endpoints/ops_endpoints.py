from fastapi import APIRouter, HTTPException

from ..core.exceptions import (
    MiningSequentialError,
    SequentialInvalidAlgorithmError,
    SequentialInvalidDataTypeError,
    TransactionalInvalidAlgorithmError,
    TransactionalInvalidDataTypeError,
)
from ..core.models.api import (
    SequentialOutputPatternSamplingRequest,
    SequentialOutputPatternSamplingResponse,
    TransactionalOutputPatternSamplingRequest,
    TransactionalOutputPatternSamplingResponse,
)
from ..domain.output_pattern_sampling import GDPS, CSSampling
from ..domain.preprocessing import DataTransformer
from ..infrastructure.storage import MinioClient
from ..utils import dataframe_to_json_records, get_file, put_file_json

router = APIRouter(prefix="/output_pattern_sampling", tags=["output_pattern_sampling"])


@router.post(
    "/transactional", response_model=TransactionalOutputPatternSamplingResponse
)
async def transactional_sampling_endpoint(
    request: TransactionalOutputPatternSamplingRequest,
):
    """
    Transactional output pattern sampling endpoint
    """
    try:
        if request.data_type != "transactional":
            raise TransactionalInvalidDataTypeError(
                "Transactional mining requires sequential data type"
            )

        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request,
        )

        transformer = DataTransformer()
        transactions = transformer.to_transactions(dataframe)
        total_transactions = len(transactions)

        if total_transactions == 0:
            raise TransactionalInvalidDataTypeError("Dataset contains no transactions")

        if request.algorithm_to_use == "gdps":
            miner = GDPS(
                k=request.k,
                m=request.m,
                u_norm=request.u_norm,
                mu=request.mu,
                alpha=request.alpha,
            )
            miner.sample(transactions)
        else:
            raise TransactionalInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for transactional output pattern sampling"
            )

        pool = miner.get_patterns_dataframe()
        statistics = miner.get_statistics()

        pool_to_save = dataframe_to_json_records(pool)

        output_path = put_file_json(
            pool_to_save,
            minio_client,
            request,
            "mined",
            "_mined.json",
        )

        sample_records = dataframe_to_json_records(pool.head(10))

        return TransactionalOutputPatternSamplingResponse(
            success=True,
            message=f"Data succesfully sampled using transactional output pattern sampling ({request.algorithm_to_use})",
            sampled_file_path=output_path,
            statistics=statistics,
            sample_data=sample_records,
        )

    except HTTPException:
        raise
    except MiningSequentialError as e:
        print(f"[ERROR] [TRANSACTIONAL OPS] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error while sampling transactional dataset: {str(e)}",
        )


@router.post("/sequential", response_model=SequentialOutputPatternSamplingResponse)
async def sequential_sampling_endpoint(
    request: SequentialOutputPatternSamplingRequest,
):
    """
    Sequential output pattern sampling endpoint
    """
    try:
        if request.data_type != "sequential":
            raise SequentialInvalidDataTypeError(
                "Sequential mining requires sequential data type"
            )

        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request,
        )

        transformer = DataTransformer()
        sequences = transformer.to_sequences(dataframe)
        total_sequences = len(sequences)

        if total_sequences == 0:
            raise SequentialInvalidDataTypeError("Dataset contains no sequences")

        if request.algorithm_to_use == "cssampling":
            print("pass here")
            miner = CSSampling(k=request.k, m=request.m, M=request.M)
            miner.sample(sequences)
        else:
            raise SequentialInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for sequential output pattern sampling"
            )

        pool = miner.get_patterns_dataframe()
        statistics = miner.get_statistics()

        pool_to_save = dataframe_to_json_records(pool)

        output_path = put_file_json(
            pool_to_save,
            minio_client,
            request,
            "mined",
            "_mined.json",
        )

        sample_records = dataframe_to_json_records(pool.head(10))

        return SequentialOutputPatternSamplingResponse(
            success=True,
            message=f"Data succesfully sampled using sequential output pattern sampling ({request.algorithm_to_use})",
            sampled_file_path=output_path,
            statistics=statistics,
            sample_data=sample_records,
        )

    except HTTPException:
        raise
    except MiningSequentialError as e:
        print(f"[ERROR] [SEQUENTIAL OPS] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error while sampling sequential dataset: {str(e)}",
        )