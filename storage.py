"""
storage.py
Cloud storage abstraction layer (Module 2 support).

Provides a single interface (save_file / delete_physical_file / read_file)
that transparently works against:
  - local disk storage (default, STORAGE_BACKEND = "local")
  - AWS S3           (STORAGE_BACKEND = "s3", requires boto3 + AWS credentials)

This lets the rest of the app (upload.py, download.py) stay storage-agnostic.
"""

import os
import shutil

from config import (
    UPLOAD_DIR,
    STORAGE_BACKEND,
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_REGION,
    S3_BUCKET_NAME,
)

_s3_client = None


def _get_s3_client():
    """Lazily create a boto3 S3 client (only imported if actually needed)."""
    global _s3_client
    if _s3_client is None:
        import boto3  # imported here so local-only setups don't need boto3 installed
        _s3_client = boto3.client(
            "s3",
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION,
        )
    return _s3_client


def _user_dir(user_id: int, folder: str = "root") -> str:
    path = os.path.join(UPLOAD_DIR, str(user_id), folder)
    os.makedirs(path, exist_ok=True)
    return path


def save_file(user_id: int, uploaded_file, folder: str = "root") -> str:
    """
    Persist an uploaded file (a Streamlit UploadedFile-like object with
    .name and .getbuffer()) to the configured storage backend.

    Returns the storage path/key used to retrieve the file later.
    """
    filename = uploaded_file.name

    if STORAGE_BACKEND == "s3":
        key = f"{user_id}/{folder}/{filename}"
        client = _get_s3_client()
        client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=key,
            Body=bytes(uploaded_file.getbuffer()),
        )
        return key

    # local backend (default)
    dest_dir = _user_dir(user_id, folder)
    dest_path = os.path.join(dest_dir, filename)
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return dest_path


def read_file(storage_path: str) -> bytes:
    """Return the raw bytes of a stored file, regardless of backend."""
    if STORAGE_BACKEND == "s3":
        client = _get_s3_client()
        obj = client.get_object(Bucket=S3_BUCKET_NAME, Key=storage_path)
        return obj["Body"].read()

    with open(storage_path, "rb") as f:
        return f.read()


def delete_physical_file(storage_path: str) -> None:
    """Remove the underlying file from storage."""
    if STORAGE_BACKEND == "s3":
        client = _get_s3_client()
        client.delete_object(Bucket=S3_BUCKET_NAME, Key=storage_path)
        return

    if os.path.exists(storage_path):
        os.remove(storage_path)


def get_file_size_mb(uploaded_file) -> float:
    """Return the size of an uploaded file in MB."""
    return round(len(uploaded_file.getbuffer()) / (1024 * 1024), 4)


def create_folder(user_id: int, folder_name: str) -> None:
    """Ensure a (local) directory exists for a new logical folder."""
    if STORAGE_BACKEND == "local":
        _user_dir(user_id, folder_name)
    # For S3, folders are purely logical (just a key prefix) — nothing to create.


def clear_user_storage(user_id: int) -> None:
    """Utility used for account cleanup / testing."""
    if STORAGE_BACKEND == "local":
        path = os.path.join(UPLOAD_DIR, str(user_id))
        if os.path.exists(path):
            shutil.rmtree(path)
