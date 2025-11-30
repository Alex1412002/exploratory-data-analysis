import json
from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import HTTPException

from ..core.models import BaseFileRequest
from ..domain.preprocessing import DataLoader
from ..infrastructure.storage import MinioClient


class SetEncoder(json.JSONEncoder):
    """
    Custom JSON encoder that converts sets to sorted lists.
    """

    def default(self, obj):
        if isinstance(obj, set):
            return sorted(list(obj))
        elif isinstance(obj, frozenset):
            return sorted(list(obj))
        return super().default(obj)


def get_file(
    minio_client: MinioClient,
    request: BaseFileRequest,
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
    request: BaseFileRequest,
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
    request: BaseFileRequest,
    subfolder: str,
    suffix: str,
):
    """
    Save DataFrame or list of dicts as JSON file to MinIO.
    """
    # handle both DataFrame and list of dicts
    if isinstance(dataframe, pd.DataFrame):
        records = dataframe.to_dict(orient="records")
    elif isinstance(dataframe, list):
        records = dataframe
    else:
        records = []

    json_string = json.dumps(records, ensure_ascii=False, indent=2, cls=SetEncoder)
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


# def dataframe_to_json_records(df: pd.DataFrame) -> list[dict]:
#     """
#     Convert DataFrame to list of dicts with sets/frozensets converted to sorted lists.
#     """
#     print("df: ", df)
#     records = df.to_dict(orient="records")

#     # convert sets and frozensets to sorted lists
#     for record in records:
#         for key, value in record.items():
#             if isinstance(value, (set, frozenset)):
#                 record[key] = sorted(list(value))

#     return records


def dataframe_to_json_records(df: pd.DataFrame) -> list[dict]:
    """
    Convert DataFrame to list of dicts with sets/frozensets/tuples converted to lists.
    """
    records = df.to_dict(orient="records")

    # Convert sets, frozensets, and tuples to lists
    for record in records:
        for key, value in record.items():
            if isinstance(value, (set, frozenset)):
                record[key] = sorted(list(value))
            elif (
                key == "pattern"
                and isinstance(value, list)
                and all(isinstance(item, tuple) and len(item) == 1 for item in value)
            ):
                record[key] = [item[0] for item in value]

    print("records: ", records)
    return records


def _tuple_to_list(obj):
    """Recursively convert tuples to lists."""
    if isinstance(obj, tuple):
        return [_tuple_to_list(item) for item in obj]
    elif isinstance(obj, (set, frozenset)):
        return sorted(list(obj))
    else:
        return obj
