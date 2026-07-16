"""
config.py
Central configuration for the Cloud-Based File Sharing Platform.
"""

import os

# ---------------------------------------------------------------------------
# Base paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DB_PATH = os.path.join(BASE_DIR, "filesharing.db")

# Make sure required folders exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# App settings
# ---------------------------------------------------------------------------
APP_NAME = "Cloud-Based File Sharing Platform"
MAX_FILE_SIZE_MB = 200          # Maximum allowed upload size (MB)
SHARE_LINK_EXPIRY_DAYS = 7      # How long a generated share link stays valid

# ---------------------------------------------------------------------------
# Cloud storage backend
# ---------------------------------------------------------------------------
# STORAGE_BACKEND options: "local"  -> stores files on disk (default, no cloud
#                                        account needed, great for learning)
#                          "s3"     -> stores files in AWS S3 (boto3)
STORAGE_BACKEND = os.environ.get("STORAGE_BACKEND", "s3")

# AWS S3 settings (only used when STORAGE_BACKEND == "s3")
# IMPORTANT: never hardcode real AWS keys here. Set these as environment
# variables (or in a local .env file that is in .gitignore) before running
# the app with STORAGE_BACKEND=s3. There are no fallback defaults on
# purpose — if they're missing, the app should fail loudly rather than
# silently using someone else's (or no) credentials.
AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.environ.get("AWS_REGION", "ap-south-2")  # short region code, e.g. ap-south-2 (Hyderabad)
S3_BUCKET_NAME = os.environ.get("S3_BUCKET_NAME")

if STORAGE_BACKEND == "s3":
    _missing = [
        name for name, val in [
            ("AWS_ACCESS_KEY_ID", AWS_ACCESS_KEY_ID),
            ("AWS_SECRET_ACCESS_KEY", AWS_SECRET_ACCESS_KEY),
            ("S3_BUCKET_NAME", S3_BUCKET_NAME),
        ] if not val
    ]
    if _missing:
        raise RuntimeError(
            "STORAGE_BACKEND is 's3' but these environment variables are not "
            f"set: {', '.join(_missing)}. Set them before running the app, "
            "e.g.:\n"
            "  export AWS_ACCESS_KEY_ID=your_key\n"
            "  export AWS_SECRET_ACCESS_KEY=your_secret\n"
            "  export AWS_REGION=ap-south-2\n"
            "  export S3_BUCKET_NAME=your-bucket-name"
        )

# ---------------------------------------------------------------------------
# Security
# ---------------------------------------------------------------------------
PBKDF2_ITERATIONS = 260_000
SALT_BYTES = 16
