from fastapi import APIRouter, HTTPException

from .models import (
    SequentialMiningRequest,
    SequentialMiningResponse,
    TransactionalMiningRequest,
    TransactionalMiningResponse,
)
from .utils import get_file, put_file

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
            raise HTTPException(
                status_code=400,
                detail="Sequential mining requires sequential data type"
            )

        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        if request.algorithm_to_use == "prefixspan":
            miner = PrefixSpanMiner(min_support=request.min_support)
            patterns_dataframe = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "spade":
            miner = SPADEMiner(min_support=request.min_support)
            patterns_dataframe = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "spam":
            raise HTTPException(
                status_code=501,
                detail="SPAM algorithm not yet implemented",
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported algorithm {request.algorithm_to_use} for sequential mining",
            )

        output_path = put_file(patterns_dataframe, minio_client, request.bucket_name, request.file_path, "mined", "_mined.txt")

        return SequentialMiningResponse(
            success=True,
            message=f"Data succesfully mined using sequential mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=patterns_dataframe.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while mining sequential dataset: {str(e)}")
    
@router.post("/transactional", response_model=TransactionalMiningResponse)
async def transactional_mining_endpoint(request: TransactionalMiningRequest):
    """
    Transactional mining endpoint
    """
    try:
        if request.data_type != "transactional":
            raise HTTPException(
                status_code=400,
                detail="Transactional mining requires transactional data type"
            )

        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        if request.algorithm_to_use == "apriori":
            miner = AprioriMiner(min_support=request.min_support)
            patterns_dataframe = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "fpgrowth":
            miner = FPGrowthMiner(min_support=request.min_support)
            patterns_dataframe = miner.fit(dataframe)
            statistics = miner.get_statistics()
        elif request.algorithm_to_use == "apriori-tid":
            raise HTTPException(
                status_code=501,
                detail="Apriori-TID algorithm not yet implemented",
            )
        elif request.algorithm_to_use == "eclat":
            raise HTTPException(
                status_code=501,
                detail="Eclat algorithm not yet implemented",
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported algorithm {request.algorithm_to_use} for transactional mining",
            )

        output_path = put_file(patterns_dataframe, minio_client, request.bucket_name, request.file_path, "cleaned", "_cleaned.txt")

        return TransactionalMiningResponse(
            success=True,
            message=f"Data succesfully mined using transactional mining ({request.algorithm_to_use})",
            mined_file_path=output_path,
            statistics=statistics,
            sample_data=patterns_dataframe.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while mining transactional dataset: {str(e)}")