from fastapi import APIRouter, HTTPException
from ..storage.minio_client import MinioClient
from ..preprocessing.loader import DataLoader
from ..preprocessing.transformer import DataTransformer
from .models import (
    AggregateRequest,
    AggregateResponse,
    BinarizeRequest,
    BinarizeResponse,
    CleanRequest,
    CleanResponse,
)
import json
import pandas as pd
from io import BytesIO
from pathlib import Path

router = APIRouter(prefix="/preprocessing", tags=["preprocessing"])

def get_file(minio_client: MinioClient, request: CleanRequest | BinarizeRequest | AggregateRequest):
    if not minio_client.file_exists(request.bucket_name, request.file_path):
        raise HTTPException(
            status_code=404,
            detail=f"Non existent file {request.file_path} in the bucket {request.bucket_name}",
        )

    file_buffer = minio_client.get_file(request.bucket_name, request.file_path)

    loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        
    dataframe = loader.load(format_type=request.format_type)

    return dataframe

def put_file(dataframe: pd.DataFrame, minio_client: MinioClient, bucket_name: str, file_path: str, subfolder: str, suffix: str):
    txt_buffer = BytesIO()
    dataframe.to_csv(txt_buffer, index=False)
    txt_data = txt_buffer.getvalue()

    original_path = Path(file_path)
    output_path = (
        f"{subfolder}/{original_path.stem.replace('_loaded', '')}{suffix}"
    )

    txt_buffer.seek(0)
    minio_client.put_file(
        bucket_name,
        output_path,
        txt_buffer,
        len(txt_data),
    )

    return output_path

@router.post("/clean", response_model=CleanResponse)
async def clean_endpoint(request: CleanRequest):
    """
    Clean data endpoint (missing values, normalization, duplicatas)
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe = transformer.clean(
            dataframe,
            request.min_length,
            request.remove_duplicates,
            request.remove_missing,
            request.normalize_names,
            request.data_type,
        )

        output_path = put_file(dataframe, minio_client, request.bucket_name, request.file_path, "cleaned", "_cleaned.txt")

        statistics = {
            "row_count": len(dataframe),
            "columns": dataframe.columns.tolist(),
            "missing_values_removed": request.remove_missing,
            "normalized": request.normalize_names,
        }

        return CleanResponse(
            success=True,
            message="Data succesfully cleaned",
            cleaned_file_path=output_path,
            statistics=statistics,
            sample_data=dataframe.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while cleaning: {str(e)}")


@router.post("/binarize", response_model=BinarizeResponse)
async def binarize_endpoint(request: BinarizeRequest):
    """
    Binarize data endpoint
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe = transformer.binarize(
            dataframe,
            request.transaction_column,
            request.item_columns,
        )

        output_path = put_file(dataframe, minio_client, request.bucket_name, request.file_path, "binary_matrices", "_binary_matrix.txt")

        statistics = {
            "row_count": len(dataframe),
            "columns": dataframe.columns.tolist(),
        }

        return BinarizeResponse(
            success=True,
            message="Data succesfully transformed into binary matrix",
            binarized_file_path=output_path,
            statistics=statistics,
            sample_data=dataframe.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while binarize: {str(e)}")


@router.post("/aggregate", response_model=AggregateResponse)
async def aggregate_endpoint(request: AggregateRequest):
    """
    Aggregate data endpoint
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe = transformer.aggregate(
            dataframe,
            request.group_by_column,
            request.item_column,
            request.data_type,
            request.order_by_column,
        )

        output_path = put_file(dataframe, minio_client, request.bucket_name, request.file_path, "aggregated", "_aggregated.txt")

        statistics = {
            "row_count": len(dataframe),
            "columns": dataframe.columns.tolist(),
        }

        return AggregateResponse(
            success=True,
            message="Data succesfully aggregated",
            aggregated_file_path=output_path,
            statistics=statistics,
            sample_data=dataframe.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error while aggregating: {str(e)}"
        )
