from fastapi import APIRouter, HTTPException

from .models import (
    SequentialMiningRequest,
    SequentialMiningResponse,
    TransactionalMiningRequest,
    TransactionalMiningResponse,
)
from .utils import get_file, put_file_json

from .error_codes import (
    MiningSequentialError,
    SequentialInvalidDataTypeError,
    SequentialInvalidAlgorithmError,
    SequentialAlgorithmNotImplementedError,
    MiningTransactionalError,
    TransactionalInvalidDataTypeError,
    TransactionalInvalidAlgorithmError,
    TransactionalAlgorithmNotImplementedError,
)
from ..mining.sequential.prefixspan import PrefixSpanMiner
from ..mining.sequential.spade import SPADEMiner
from ..mining.transactional.apriori import AprioriMiner
from ..mining.transactional.fpgrowth import FPGrowthMiner
from ..storage.minio_client import MinioClient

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

        if request.algorithm_to_use == "prefixspan":
            miner = PrefixSpanMiner(min_support=request.min_support)
            patterns = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "spade":
            miner = SPADEMiner(min_support=request.min_support)
            patterns = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "spam":
            raise SequentialAlgorithmNotImplementedError(
                "SPAM algorithm not yet implemented"
            )
        else:
            raise SequentialInvalidAlgorithmError(
                f"Unsupported algorithm {request.algorithm_to_use} for sequential mining"
            )

        # Convert patterns to dict with metrics
        patterns_with_metrics = []
        for pattern in patterns:
            pattern_dict = {
                "pattern": list(pattern.sequence)
                if hasattr(pattern, "sequence")
                else sorted(list(pattern.items)),
                "support_count": pattern.support,
                "support_ratio": pattern.support_ratio,
            }
            patterns_with_metrics.append(pattern_dict)

        print(patterns_with_metrics)

        output_path = put_file_json(
            patterns_with_metrics,
            minio_client,
            request.bucket_name,
            request.file_path,
            "mined",
            "_mined.json",
            request.data_type,
        )

        return SequentialMiningResponse(
            success=True,
            message=f"Data succesfully mined using sequential mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=patterns_with_metrics[:10],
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

        if request.algorithm_to_use == "apriori":
            miner = AprioriMiner(min_support=request.min_support)
            patterns = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "fpgrowth":
            miner = FPGrowthMiner(min_support=request.min_support)
            patterns = miner.fit(dataframe)
            statistics = miner.get_statistics()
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

        # Convert patterns to dict with metrics
        patterns_with_metrics = []
        for pattern in patterns:
            pattern_dict = {
                "pattern": sorted(list(pattern.items)),
                "support_count": pattern.support,
                "support_ratio": pattern.support_ratio,
            }

            # Add rule metrics if available (for patterns with length >= 2)
            if pattern.confidence is not None:
                pattern_dict["confidence"] = pattern.confidence
            if pattern.lift is not None:
                pattern_dict["lift"] = pattern.lift
            if pattern.leverage is not None:
                pattern_dict["leverage"] = pattern.leverage
            if pattern.conviction is not None:
                pattern_dict["conviction"] = pattern.conviction

            patterns_with_metrics.append(pattern_dict)

        output_path = put_file_json(
            patterns_with_metrics,
            minio_client,
            request.bucket_name,
            request.file_path,
            "mined",
            "_mined.json",
            request.data_type,
        )

        return TransactionalMiningResponse(
            success=True,
            message=f"Data succesfully mined using transactional mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=patterns_with_metrics[:10],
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
