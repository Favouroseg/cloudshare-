from fastapi import FastAPI, UploadFile, File
import boto3
import os
from dotenv import load_dotenv
import uuid
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status
from datetime import datetime, timedelta
from typing import Annotated
from pydantic import BaseModel

app = FastAPI()

load_dotenv()

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)
BUCKET_NAME= os.getenv("AWS_BUCKET_NAME")

dynamodb = boto3.resource(
    "dynamodb",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)
table = dynamodb.Table("cloudshare-files")

SECRET_KEY = "1gbtyhstsbydhynrcejyyujbrrygyhtg1234uuh756t564cbuujn"
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="token")

fake_user = {
    "username": "favour",
    "password": bcrypt_context.hash("password123")
}

def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


@app.get("/")
def root():
    return{"message":"Cloudshare API is running"}

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != fake_user["username"]:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not bcrypt_context.verify(form_data.password, fake_user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    token = jwt.encode({"sub": form_data.username}, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), current_user: Annotated[str, Depends(get_current_user)] = None):
    file_key = f"{uuid.uuid4()}_{file.filename}"
    s3.upload_fileobj(file.file, BUCKET_NAME, file_key)
    url = f"https://{BUCKET_NAME}.s3.{os.getenv('AWS_REGION')}.amazonaws.com/{file_key}"
    table.put_item(Item={
    "file_key": file_key,
    "filename": file.filename,
    "url": url,
    "uploaded_at": str(datetime.now())
     })
    return {"filename": file.filename, "url": url}

@app.get("/download/{file_key}")
def download_file(file_key: str):
    url = s3.generate_presigned_url(
    "get_object",
    Params={"Bucket": BUCKET_NAME, "Key": file_key},
    ExpiresIn=3600
    )
    return {"url": url}

@app.get("/files")
def fetch_records():
    records= table.scan()
    return records["Items"]

