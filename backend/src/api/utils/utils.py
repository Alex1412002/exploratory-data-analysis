from fastapi import HTTPException
from io import BytesIO
from pathlib import Path
import json

from ...preprocessing.loader import DataLoader
from ...storage.minio_client import MinioClient
from ...mining.base import Pattern

from ..models import PreprocessingRequest

import pandas as pd


def get_file(
    minio_client: MinioClient,
    request: PreprocessingRequest,
):
    """
    Get DataFrame from MinIO using DataLoader.
    """
    if not minio_client.file_exists(request.bucket_name, request.file_path):
        print("[ERROR] File does not exist:", request.file_path)
        raise HTTPException(
            status_code=404,
            detail=f"Non existent file {request.file_path} in the bucket {request.bucket_name}",
        )

    dataframe = DataLoader.from_minio(
        minio_client, request.bucket_name, request.file_path, request.file_type
    )

    return dataframe


def put_file(
    dataframe: pd.DataFrame,
    minio_client: MinioClient,
    request: PreprocessingRequest,
    subfolder: str,
    suffix: str,
):
    """
    Save DataFrame as CSV/TXT file to MinIO.
    """
    txt_buffer = BytesIO()
    dataframe.to_csv(txt_buffer, index=False)
    txt_data = txt_buffer.getvalue()

    original_path = Path(request.file_path)
    output_path = f"{subfolder}/{original_path.stem.replace('_loaded', '')}{suffix}"

    txt_buffer.seek(0)
    minio_client.put_file(
        request.bucket_name,
        output_path,
        txt_buffer,
        len(txt_data),
    )

    return output_path


def put_file_json(
    dataframe,
    minio_client: MinioClient,
    request: PreprocessingRequest,
    subfolder: str,
    suffix: str,
):
    """
    Save DataFrame or list of dicts as JSON file to MinIO.
    """
    # Handle both DataFrame and list of dicts
    if isinstance(dataframe, pd.DataFrame):
        records = dataframe.to_dict(orient="records")
        columns = dataframe.columns.tolist()
    elif isinstance(dataframe, list):
        records = dataframe
        columns = list(dataframe[0].keys()) if dataframe else []
    else:
        records = []
        columns = []

    json_data_dict = {
        "dataframe": records,
    }

    if request.data_type:
        json_data_dict["data_type"] = request.data_type

    json_data_dict["columns"] = columns
    json_data_dict["row_count"] = len(records)

    json_string = json.dumps(json_data_dict, ensure_ascii=False, indent=2)
    json_buffer = BytesIO(json_string.encode("utf-8"))

    original_path = Path(request.file_path)
    output_path = f"{subfolder}/{original_path.stem.replace('_loaded', '')}{suffix}"

    minio_client.put_file(
        request.bucket_name,
        output_path,
        json_buffer,
        len(json_string.encode("utf-8")),
    )

    return output_path


def patterns_to_dataframe(
    patterns: list[Pattern],
    total_sequences: int,
    *,
    is_sequential: bool,
) -> pd.DataFrame:
    columns = [
        "pattern",
        "pattern_str",
        "length",
        "support",
        "support_ratio",
        "transactions",
    ]

    if not patterns:
        return pd.DataFrame(columns=columns)

    separator = " -> " if is_sequential else ", "
    rows = []
    for pattern in patterns:
        ordered_items = (
            list(getattr(pattern, "sequence", []))
            if hasattr(pattern, "sequence")
            else sorted(pattern.items)
        )
        rows.append(
            {
                "pattern": ordered_items,
                "pattern_str": separator.join(str(item) for item in ordered_items),
                "length": len(ordered_items),
                "support": pattern.support,
                "support_ratio": pattern.support / total_sequences
                if total_sequences
                else None,
                "transactions": sorted(pattern.transactions)
                if pattern.transactions is not None
                else None,
            }
        )

    return pd.DataFrame(rows, columns=columns)
