import json

from fastapi import APIRouter, HTTPException

from ...mining import (
    AprioriMiner,
    FPGrowthMiner,
    PrefixSpanMiner,
    SPADEMiner,
    build_pattern_pool,
)
from ...preprocessing import DataTransformer
from ...storage.minio_client import MinioClient
from ..error_codes import (
    MiningSequentialError,
    MiningTransactionalError,
    SequentialAlgorithmNotImplementedError,
    SequentialInvalidAlgorithmError,
    SequentialInvalidDataTypeError,
    TransactionalAlgorithmNotImplementedError,
    TransactionalInvalidAlgorithmError,
    TransactionalInvalidDataTypeError,
)
from ..models import (
    SequentialMiningRequest,
    SequentialMiningResponse,
    TransactionalMiningRequest,
    TransactionalMiningResponse,
)
from ..utils import get_file, put_file_json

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
            request.bucket_name,
            request.file_path,
            request.data_type,
            request.format_type,
        )

        transformer = DataTransformer()
        sequences = transformer.to_sequences(dataframe)
        total_sequences = len(sequences)

        if total_sequences == 0:
            raise SequentialInvalidDataTypeError("Dataset contains no sequences")

        if request.algorithm_to_use == "prefixspan":
            miner = PrefixSpanMiner(min_support=request.min_support)
            patterns = miner.fit(sequences)
        elif request.algorithm_to_use == "spade":
            miner = SPADEMiner(min_support=request.min_support)
            patterns = miner.fit(sequences)
        elif request.algorithm_to_use == "spam":
            raise SequentialAlgorithmNotImplementedError(
                "SPAM algorithm not yet implemented"
            )
        else:
            raise SequentialInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for sequential mining"
            )

        # patterns_dataframe = patterns_to_dataframe(
        #     patterns, total_sequences, is_sequential=True
        # )

        pool = build_pattern_pool(patterns, total_sequences, is_sequential=True)

        statistics = miner.get_statistics()

        output_path = put_file_json(
            # patterns_dataframe,
            pool,
            minio_client,
            request,
            "mined",
            "_mined.json",
            metadata={
                "statistics": statistics,
                "algorithm": request.algorithm_to_use,
                "total_sequences": total_sequences,
            },
        )

        return SequentialMiningResponse(
            success=True,
            message=f"Data succesfully mined using sequential mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            # sample_data=patterns_dataframe[:10],
            sample_data=pool[:10],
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

        dataframe = get_file(
            minio_client,
            request.bucket_name,
            request.file_path,
            request.data_type,
            request.format_type,
        )

        transformer = DataTransformer()
        transactions = transformer.to_transactions(dataframe)
        total_transactions = len(transactions)

        if total_transactions == 0:
            raise TransactionalInvalidDataTypeError("Dataset contains no transactions")

        if request.algorithm_to_use == "apriori":
            miner = AprioriMiner(min_support=request.min_support)
            patterns = miner.fit(transactions)
        elif request.algorithm_to_use == "fpgrowth":
            miner = FPGrowthMiner(min_support=request.min_support)
            patterns = miner.fit(transactions)
        elif request.algorithm_to_use == "apriori-tid":
            raise TransactionalAlgorithmNotImplementedError(
                "Apriori-TID algorithm not yet implemented"
            )
        elif request.algorithm_to_use == "eclat":
            raise TransactionalAlgorithmNotImplementedError(
                "Eclat algorithm not yet implemented"
            )
        else:
            raise TransactionalInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for transactional mining"
            )

        # patterns_dataframe = patterns_to_dataframe(
        #     patterns, total_transactions, is_sequential=False
        # )

        pool = build_pattern_pool(patterns, total_transactions, is_sequential=True)

        statistics = miner.get_statistics()

        output_path = put_file_json(
            # patterns_dataframe,
            pool,
            minio_client,
            request,
            "mined",
            "_mined.json",
            metadata={
                "statistics": statistics,
                "algorithm": request.algorithm_to_use,
                "total_transactions": total_transactions,
            },
        )

        return TransactionalMiningResponse(
            success=True,
            message=f"Data succesfully mined using transactional mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            # sample_data=patterns_dataframe[:10],
            sample_data=pool[:10],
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
