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


@router.post("/clean", response_model=CleanResponse)
async def clean_endpoint(request: CleanRequest):
    """
    Clean data endpoint (missing values, normalization, duplicatas)
    """
    try:
        minio_client = MinioClient()
        print("Received clean request:", request)
        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"Non existent file {request.file_path} in the bucket {request.bucket_name}",
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
        
        # Charger les données
        loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        df = loader.load(format_type=request.format_type)
        data = json.loads(file_buffer.read().decode("utf-8"))
        df = pd.DataFrame(data["dataframe"])

        print("Data loaded, starting cleaning process")
        print(df.head())
        
        transformer = DataTransformer()

        df = transformer.clean(
            df,
            request.min_length,
            request.remove_duplicates,
            request.remove_missing,
            request.normalize_names,
            request.data_type,
        )

        cleaned_data = {
            "dataframe": df.to_dict(orient="records"),
            "data_type": request.data_type,
        }

        json_data = json.dumps(cleaned_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = (
            f"cleaned/{original_path.stem.replace('_loaded', '')}_cleaned.json"
        )

        minio_client.put_file(
            request.bucket_name,
            output_path,
            json_buffer,
            len(json_data.encode("utf-8")),
        )

        statistics = {
            "row_count": len(df),
            "columns": df.columns.tolist(),
            "missing_values_removed": request.remove_missing,
            "normalized": request.normalize_names,
        }

        return CleanResponse(
            success=True,
            message="Data succesfully cleaned",
            cleaned_file_path=output_path,
            statistics=statistics,
            sample_data=df.head(10).to_dict(orient="records"),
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

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"Non existent aggregated file {request.file_path} in the bucket {request.bucket_name}",
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)

        loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        df = loader.load(format_type=request.format_type)
        data = json.loads(file_buffer.read().decode("utf-8"))
        df = pd.DataFrame(data["dataframe"])

        transformer = DataTransformer()

        binary_matrix = transformer.binarize(
            df,
            request.transaction_column,
            request.item_columns,
        )

        json_data = json.dumps(binary_matrix, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = f"binary_matrices/{original_path.stem.replace('_cleaned', '')}_binary_matrix.json"

        minio_client.put_file(
            request.bucket_name,
            output_path,
            json_buffer,
            len(json_data.encode("utf-8")),
        )

        statistics = {
            "row_count": len(binary_matrix),
            "columns": binary_matrix.columns.tolist(),
        }

        return BinarizeResponse(
            success=True,
            message="Data succesfully transformed into binary matrix",
            binarized_file_path=output_path,
            statistics=statistics,
            sample_data=binary_matrix.head(10).to_dict(orient="records"),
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

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"Non existent cleaned file {request.file_path} in the bucket {request.bucket_name}",
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)

        # Charger les données
        loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        df = loader.load(format_type=request.format_type)
        data = json.loads(file_buffer.read().decode("utf-8"))
        df = pd.DataFrame(data["dataframe"])

        transformer = DataTransformer()

        aggregated_data = transformer.aggregate(
            df,
            request.group_by_column,
            request.item_column,
            request.data_type,
            request.order_by_column,
        )

        json_data = json.dumps(aggregated_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = f"binary_matrices/{original_path.stem.replace('_cleaned', '')}_binary_matrix.json"

        minio_client.put_file(
            request.bucket_name,
            output_path,
            json_buffer,
            len(json_data.encode("utf-8")),
        )

        statistics = {
            "row_count": len(aggregated_data),
            "columns": aggregated_data.columns.tolist(),
        }

        return AggregateResponse(
            success=True,
            message="Data succesfully aggregated",
            aggregated_file_path=output_path,
            statistics=statistics,
            sample_data=aggregated_data.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error while aggregating: {str(e)}"
        )
