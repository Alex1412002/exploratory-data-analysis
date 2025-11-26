from fastapi import APIRouter, HTTPException

from ...preprocessing.transformer import (
    DataTransformer,
)
from ...storage.minio_client import MinioClient
from ..error_codes import (
    DataAggregationError,
    DataBinarizationError,
    DataCleaningError,
    DataEncodingError,
)
from ..models import (
    AggregateRequest,
    AggregateResponse,
    BinarizeRequest,
    BinarizeResponse,
    CleanRequest,
    CleanResponse,
    EncodeRequest,
    EncodeResponse,
)
from ..utils import get_file, put_file_json

router = APIRouter(prefix="/preprocessing", tags=["preprocessing"])


@router.post("/clean", response_model=CleanResponse)
async def clean_endpoint(request: CleanRequest):
    """
    Clean data endpoint (missing values, normalization, duplicatas)
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe = transformer.clean(dataframe, request)

        output_path = put_file_json(
            dataframe, minio_client, request, "cleaned", "_cleaned.json"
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

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe = transformer.binarize(dataframe, request)

        output_path = put_file_json(
            dataframe, minio_client, request, "binary_matrices", "_binary_matrix.json"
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
        print(request)
        minio_client = MinioClient()
        print("avant crash")
        dataframe = get_file(minio_client, request)
        print("apres crash")

        transformer = DataTransformer()

        dataframe = transformer.aggregate(dataframe, request)

        output_path = put_file_json(
            dataframe, minio_client, request, "aggregated", "_aggregated.json"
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



@router.post("/encode", response_model=EncodeResponse)
async def encode_endpoint(request: EncodeRequest):
    """
    Encode data endpoint (transform item names into integers)
    """
    try:
        minio_client = MinioClient()

        dataframe = get_file(minio_client, request)

        transformer = DataTransformer()

        dataframe, vocabulary = transformer.encode_items(dataframe)

        output_path = put_file_json(
            dataframe, minio_client, request, "encoded", "_encoded.json"
        )

        statistics = {
            "vocabulary": vocabulary,
            "num_unique_items": len(vocabulary),
            "num_transactions": len(dataframe),
        }

        return EncodeResponse(
            success=True,
            message="Data succesfully encoded",
            encoded_file_path=output_path,
            statistics=statistics,
            sample_data=None,
        )
    except HTTPException:
        raise
    except DataEncodingError as e:
        print(f"[ERROR] [ENCODE] (code {e.error_code}): {e.message}")
        raise HTTPException(status_code=e.error_code, detail=e.message)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error while encoding: {str(e)}")
