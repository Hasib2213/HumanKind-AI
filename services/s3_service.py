import io
import boto3
from config import settings


def get_s3_client():
    return boto3.client(
        "s3",
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name=settings.S3_REGION,
    )


def upload_audio_to_s3(audio_bytes: bytes, filename: str) -> str:
    """
    Uploads audio bytes to AWS S3 and returns the public access URL.
    """
    s3_client = get_s3_client()
    file_obj = io.BytesIO(audio_bytes)
    
    # Try public-read first, fallback to standard upload if ACL is blocked by bucket policy
    try:
        s3_client.upload_fileobj(
            file_obj,
            settings.S3_BUCKET_NAME,
            filename,
            ExtraArgs={"ACL": "public-read", "ContentType": "audio/mpeg"}
        )
    except Exception:
        file_obj.seek(0)
        s3_client.upload_fileobj(
            file_obj,
            settings.S3_BUCKET_NAME,
            filename,
            ExtraArgs={"ContentType": "audio/mpeg"}
        )
        
    # Construct and return the public URL
    endpoint = settings.S3_ENDPOINT.rstrip("/")
    return f"{endpoint}/{filename}"
