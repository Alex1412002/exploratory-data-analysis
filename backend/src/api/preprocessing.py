from fastapi import APIRouter, HTTPException

from .models import (
    AggregateRequest,
    AggregateResponse,
    BinarizeRequest,
    BinarizeResponse,
    CleanRequest,
    CleanResponse,
)
from .utils import get_file, put_file_json

from ..api.error_codes.preprocessing_error_codes import (
    DataCleaningError,
    DataAggregationError,
    DataBinarizationError,
)
from ..preprocessing.transformer import (
    DataTransformer,
)
from ..storage.minio_client import MinioClient

router = APIRouter(prefix="/preprocessing", tags=["preprocessing"])


@router.post("/clean", response_model=CleanResponse)
async def clean_endpoint(request: CleanRequest):
    """
    Clean data endpoint (missing values, normalization, duplicatas)
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request.bucket_name,
            request.file_path,
            request.data_type,
            request.format_type,
        )

        transformer = DataTransformer()

        dataframe = transformer.clean(
            dataframe,
            request.min_length,
            request.remove_duplicates,
            request.remove_missing,
            request.normalize_names,
            request.data_type,
        )

        output_path = put_file_json(
            dataframe,
            minio_client,
            request.bucket_name,
            request.file_path,
            "cleaned",
            "_cleaned.json",
            request.data_type,
        )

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
    except DataCleaningError as e:
        print(f"[ERROR] [CLEAN] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error while cleaning: {str(e)}")


@router.post("/binarize", response_model=BinarizeResponse)
async def binarize_endpoint(request: BinarizeRequest):
    """
    Binarize data endpoint
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request.bucket_name,
            request.file_path,
            request.data_type,
            request.format_type,
        )

        transformer = DataTransformer()

        dataframe = transformer.binarize(
            dataframe,
            request.transaction_column,
            request.item_columns,
        )

        output_path = put_file_json(
            dataframe,
            minio_client,
            request.bucket_name,
            request.file_path,
            "binary_matrices",
            "_binary_matrix.json",
            request.data_type,
        )

        statistics = {
            "row_count": len(dataframe),
            "column_count": len(dataframe.columns),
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
    except DataBinarizationError as e:
        print(f"[ERROR] [BINARIZE] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while binarize: {str(e)}")


@router.post("/aggregate", response_model=AggregateResponse)
async def aggregate_endpoint(request: AggregateRequest):
    """
    Aggregate data endpoint
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request.bucket_name,
            request.file_path,
            request.data_type,
            request.format_type,
        )

        transformer = DataTransformer()

        print("group_by_column: ", request.group_by_column)
        print("item_column: ", request.item_column)
        print("data_type: ", request.data_type)
        print("order_by_column: ", request.order_by_column)

        dataframe = transformer.aggregate(
            dataframe,
            request.group_by_column,
            request.item_column,
            request.data_type,
            request.order_by_column,
        )

        output_path = put_file_json(
            dataframe,
            minio_client,
            request.bucket_name,
            request.file_path,
            "aggregated",
            "_aggregated.json",
            request.data_type,
        )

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
    except DataAggregationError as e:
        print(f"[ERROR] [AGGREGATE] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error while aggregating: {str(e)}"
        )
