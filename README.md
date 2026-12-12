# S3 Secure File Vault

A Python command-line prototype for managing files in a private Amazon S3 bucket using Boto3.

## Features
- Create an S3 bucket with public access blocked.
- Enable default server-side encryption (SSE-S3 / AES256).
- Enable bucket versioning.
- Upload, list, and download files.
- Generate temporary pre-signed download URLs.
- Include a sample IAM policy scoped to a single bucket.

## Architecture
Local file -> Python CLI (Boto3) -> Private Amazon S3 bucket

## Setup
Requirements: Python 3.10+, an AWS account, and an IAM identity permitted to manage the target bucket.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
aws configure
```

Never put AWS access keys in source code or commit credentials to GitHub.

## Commands
Bucket names must be globally unique. Choose a unique lowercase name.

```bash
python src/s3_vault.py --region ap-south-1 create-bucket YOUR-UNIQUE-BUCKET
python src/s3_vault.py --region ap-south-1 upload YOUR-UNIQUE-BUCKET ./sample.txt
python src/s3_vault.py --region ap-south-1 list YOUR-UNIQUE-BUCKET
python src/s3_vault.py --region ap-south-1 download YOUR-UNIQUE-BUCKET sample.txt ./downloads/sample.txt
python src/s3_vault.py --region ap-south-1 presign YOUR-UNIQUE-BUCKET sample.txt --expiry 300
```

## Security
The project keeps the bucket private and blocks all public-access settings. Pre-signed URLs are temporary bearer links: anyone who has the URL can access that object until it expires. Do not upload sensitive data. S3 usage can incur charges; check current AWS pricing and clean up test resources.

## IAM policy
`policies/s3-vault-user-policy.json` is a sample object-access policy. Replace the bucket placeholder and review permissions before use. Bucket creation and configuration may require additional permissions for the setup identity.

## Tests
The unit tests use mocks and do not contact AWS:

```bash
python -m unittest discover -s tests -v
```

## Prototype status and honest demonstration note
This repository contains the source-code prototype and setup instructions. The included tests verify selected application logic with mocked S3 calls. It has **not** been deployed to or verified against a live AWS account. A live AWS demonstration requires valid AWS credentials and may incur charges. Do not describe it as a deployed or live-tested AWS application until those steps have actually been completed.

## Resume description (after reviewing the code)
**S3 Secure File Vault | Python, AWS S3, Boto3, IAM**  
Built a Python CLI prototype for private S3 file management, including upload/download operations, object listing, bucket public-access blocking, server-side encryption, versioning, and temporary pre-signed URLs.
