# CloudShare API

A cloud-based file sharing REST API built with FastAPI and AWS. Users can upload files to S3, get shareable download links, and view all uploaded files. Endpoints are protected with JWT authentication.

## Tech Stack
- FastAPI
- AWS S3 (file storage)
- AWS DynamoDB (file metadata)
- boto3
- JWT (authentication)
- AWS Lambda + API Gateway (serverless deployment)

## Endpoints
- `GET /` — health check
- `POST /token` — login and get JWT token
- `POST /upload` — upload a file to S3 (protected)
- `GET /download/{file_key}` — get a presigned download link
- `GET /files` — list all uploaded files

## Setup

1. Clone the repo
2. Create a virtual environment and activate it
3. Install dependencies: `pip install -r requirements.txt`
4. Create a `.env` file with the following:

```env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_BUCKET_NAME=your_bucket_name
AWS_REGION=us-east-1
```

5. Run the app: `uvicorn main:app --reload`

## Author
Favour Oseghale