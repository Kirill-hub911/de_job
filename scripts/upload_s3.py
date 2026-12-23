import os
import sys
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

BUCKET = "de-job-raw"


def get_client():
    return boto3.client(
        "s3",
        endpoint_url=os.getenv("S3_ENDPOINT", "http://localhost:9000"),
        aws_access_key_id=os.environ["MINIO_ROOT_USER"],
        aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"],
        region_name="us-east-1",
    )


def ensure_bucket(s3):
    try:
        s3.head_bucket(Bucket=BUCKET)
    except ClientError:
        s3.create_bucket(Bucket=BUCKET)


def upload(path: Path) -> str:
    s3 = get_client()
    ensure_bucket(s3)
    day = path.stem.replace("checks_", "")
    key = f"checks/dt={day}/{path.name}"
    s3.upload_file(str(path), BUCKET, key)
    return key


if __name__ == "__main__":
    file_path = Path(sys.argv[1])
    key = upload(file_path)
    print(f"Загружено: s3://{BUCKET}/{key}")