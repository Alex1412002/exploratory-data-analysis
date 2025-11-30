import json

from fastapi import APIRouter, HTTPException

from ..core.exceptions import (
    MiningSequentialError,
    MiningTransactionalError,
    SequentialInvalidAlgorithmError,
    SequentialInvalidDataTypeError,
    TransactionalInvalidAlgorithmError,
    TransactionalInvalidDataTypeError,
)
from ..core.models.api import (
    SequentialMiningRequest,
    SequentialMiningResponse,
    TransactionalMiningRequest,
    TransactionalMiningResponse,
)
from ..domain.mining import (
    AprioriMiner,
    EclatMiner,
    FPGrowthMiner,
    PrefixSpanMiner,
    SPADEMiner,
    SPAMMiner,
)
from ..domain.preprocessing import DataTransformer
from ..infrastructure.storage import MinioClient
from ..utils import dataframe_to_json_records, get_file, put_file_json

router = APIRouter(prefix="/mining", tags=["mining"])


@router.post("/sequential", response_model=SequentialMiningResponse)
async def sequential_mining_endpoint(request: SequentialMiningRequest):
    """
    Sequential mining endpoint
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

        if request.algorithm_to_use == "prefixspan":
            miner = PrefixSpanMiner(min_support=request.min_support)
            miner.fit(sequences)
        elif request.algorithm_to_use == "spade":
            miner = SPADEMiner(min_support=request.min_support)
            miner.fit(sequences)
        elif request.algorithm_to_use == "spam":
            miner = SPAMMiner(min_support=request.min_support)
            miner.fit(sequences)
        else:
            raise SequentialInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for sequential mining"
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

        return SequentialMiningResponse(
            success=True,
            message=f"Data succesfully mined using sequential mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=sample_records,
        )

    except HTTPException:
        raise
    except MiningSequentialError as e:
        print(f"[ERROR] [SEQUENTIAL MINING] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Error while mining sequential dataset: {str(e)}"
        )


@router.post("/transactional", response_model=TransactionalMiningResponse)
async def transactional_mining_endpoint(request: TransactionalMiningRequest):
    """
    Transactional mining endpoint
    """
    try:
        if request.data_type != "transactional":
            raise TransactionalInvalidDataTypeError(
                "Transactional mining requires transactional data type"
            )

        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()
        transactions = transformer.to_transactions(dataframe)
        total_transactions = len(transactions)

        if total_transactions == 0:
            raise TransactionalInvalidDataTypeError("Dataset contains no transactions")

        if request.algorithm_to_use == "apriori":
            miner = AprioriMiner(min_support=request.min_support)
            miner.fit(transactions)
        elif request.algorithm_to_use == "fpgrowth":
            miner = FPGrowthMiner(min_support=request.min_support)
            miner.fit(transactions)
        elif request.algorithm_to_use == "eclat":
            miner = EclatMiner(min_support=request.min_support)
            miner.fit(transactions)
        else:
            raise TransactionalInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for transactional mining"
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

        return TransactionalMiningResponse(
            success=True,
            message=f"Data succesfully mined using transactional mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=sample_records,
        )

    except HTTPException:
        raise
    except MiningTransactionalError as e:
        print(f"[ERROR] [TRANSACTIONAL MINING] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error while mining transactional dataset: {str(e)}",
        )


@router.get("/result")
async def get_mining_result(bucket_name: str, file_path: str):
    """Return the stored mined file content from MinIO."""
    try:
        minio_client = MinioClient()
        file_buffer = minio_client.get_file(bucket_name, file_path)
        payload = file_buffer.read().decode("utf-8")
        data = json.loads(payload) if payload else {}
        return data
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error while loading mined result: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load mined result file: {str(e)}",
        )
