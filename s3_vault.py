import argparse
import os
from pathlib import Path
import boto3
from botocore.exceptions import ClientError

def client(region):
    return boto3.client("s3", region_name=region)

def create_bucket(s3, bucket):
    """Create a private bucket with public access blocked, encryption and versioning."""
    s3.create_bucket(Bucket=bucket)
    s3.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": True, "IgnorePublicAcls": True,
            "BlockPublicPolicy": True, "RestrictPublicBuckets": True
        }
    )
    s3.put_bucket_encryption(
        Bucket=bucket,
        ServerSideEncryptionConfiguration={"Rules": [{
            "ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}
        }]}
    )
    s3.put_bucket_versioning(
        Bucket=bucket, VersioningConfiguration={"Status": "Enabled"}
    )
    print(f"Configured private bucket: {bucket}")

def upload(s3, bucket, filename, key=None):
    path = Path(filename)
    if not path.is_file():
        raise FileNotFoundError(path)
    key = key or path.name
    s3.upload_file(str(path), bucket, key)
    print(f"Uploaded {path.name} as {key}")

def list_objects(s3, bucket):
    response = s3.list_objects_v2(Bucket=bucket)
    objects = response.get("Contents", [])
    if not objects:
        print("No objects found.")
    for obj in objects:
        print(f"{obj['Key']} ({obj['Size']} bytes)")

def download(s3, bucket, key, destination):
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    s3.download_file(bucket, key, destination)
    print(f"Downloaded {key} to {destination}")

def presign(s3, bucket, key, expiry):
    if not 1 <= expiry <= 604800:
        raise ValueError("Expiry must be from 1 to 604800 seconds.")
    url = s3.generate_presigned_url(
        "get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=expiry
    )
    print(url)
    return url

def main():
    parser = argparse.ArgumentParser(description="Private Amazon S3 file vault")
    parser.add_argument("--region", default=os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("create-bucket"); p.add_argument("bucket")
    p = sub.add_parser("upload"); p.add_argument("bucket"); p.add_argument("file"); p.add_argument("--key")
    p = sub.add_parser("list"); p.add_argument("bucket")
    p = sub.add_parser("download"); p.add_argument("bucket"); p.add_argument("key"); p.add_argument("destination")
    p = sub.add_parser("presign"); p.add_argument("bucket"); p.add_argument("key"); p.add_argument("--expiry", type=int, default=300)
    args = parser.parse_args()
    s3 = client(args.region)
    try:
        if args.action == "create-bucket":
            if args.region == "us-east-1":
                s3.create_bucket(Bucket=args.bucket)
                s3.put_public_access_block(Bucket=args.bucket, PublicAccessBlockConfiguration={
                    "BlockPublicAcls": True, "IgnorePublicAcls": True,
                    "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
                s3.put_bucket_encryption(Bucket=args.bucket, ServerSideEncryptionConfiguration={
                    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]})
                s3.put_bucket_versioning(Bucket=args.bucket, VersioningConfiguration={"Status": "Enabled"})
            else:
                s3.create_bucket(Bucket=args.bucket, CreateBucketConfiguration={"LocationConstraint": args.region})
                s3.put_public_access_block(Bucket=args.bucket, PublicAccessBlockConfiguration={
                    "BlockPublicAcls": True, "IgnorePublicAcls": True,
                    "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
                s3.put_bucket_encryption(Bucket=args.bucket, ServerSideEncryptionConfiguration={
                    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]})
                s3.put_bucket_versioning(Bucket=args.bucket, VersioningConfiguration={"Status": "Enabled"})
            print(f"Created and secured bucket: {args.bucket}")
        elif args.action == "upload": upload(s3, args.bucket, args.file, args.key)
        elif args.action == "list": list_objects(s3, args.bucket)
        elif args.action == "download": download(s3, args.bucket, args.key, args.destination)
        elif args.action == "presign": presign(s3, args.bucket, args.key, args.expiry)
    except ClientError as e:
        raise SystemExit(f"AWS request failed: {e}")

if __name__ == "__main__":
    main()
