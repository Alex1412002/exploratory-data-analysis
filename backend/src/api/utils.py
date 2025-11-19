from fastapi import HTTPException
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, Optional
import json

from ..preprocessing.loader import DataLoader
from ..storage.minio_client import MinioClient

import pandas as pd

def get_file(minio_client: MinioClient, bucket_name: str, file_path: str, data_type: str, format_type: str):
    """
    Get DataFrame from MinIO using DataLoader.
    """
    if not minio_client.file_exists(bucket_name, file_path):
        print("[ERROR] File does not exist:", file_path)
        raise HTTPException(
            status_code=404,
            detail=f"Non existent file {file_path} in the bucket {bucket_name}",
        )

    dataframe = DataLoader.from_minio(minio_client, bucket_name, file_path, format_type)

    return dataframe

def put_file(dataframe: pd.DataFrame, minio_client: MinioClient, bucket_name: str, file_path: str, subfolder: str, suffix: str):
    """
    Save DataFrame as CSV/TXT file to MinIO.
    """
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

def put_file_json(
    dataframe: pd.DataFrame,
    minio_client: MinioClient,
    bucket_name: str,
    file_path: str,
    subfolder: str,
    suffix: str,
    data_type: str = None,
    metadata: Optional[Dict[str, Any]] = None,
):
    """
    Save DataFrame as JSON file to MinIO.
    """
    json_data_dict = {
        "dataframe": dataframe.to_dict(orient="records"),
    }
    
    if data_type:
        json_data_dict["data_type"] = data_type
    
    json_data_dict["columns"] = dataframe.columns.tolist()
    json_data_dict["row_count"] = len(dataframe)

    if metadata:
        json_data_dict["metadata"] = metadata
    
    json_string = json.dumps(json_data_dict, ensure_ascii=False, indent=2)
    json_buffer = BytesIO(json_string.encode('utf-8'))
    
    original_path = Path(file_path)
    output_path = (
        f"{subfolder}/{original_path.stem.replace('_loaded', '')}{suffix}"
    )
    
    minio_client.put_file(
        bucket_name,
        output_path,
        json_buffer,
        len(json_string.encode('utf-8')),
    )
    
    return output_path