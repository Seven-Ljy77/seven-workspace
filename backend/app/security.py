import os
from datetime import datetime , timezone , timedelta
import secrets
from dotenv import load_dotenv
from pwdlib import PasswordHash
import jwt
import hashlib

load_dotenv()

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"])
REFRESH_TOKEN_EXPIRE_HOURS = int(os.environ["REFRESH_TOKEN_EXPIRE_HOURS"])
ALGORITHM = os.environ["ALGORITHM"]

def hash_password(password : str) -> str :
    return PasswordHash.recommended().hash(password)

def check_password_hash(password : str , hashed_password : str) -> bool :
    return PasswordHash.recommended().verify(password , hashed_password)

def create_accesstoken(id : int) -> str :
    expire_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub" : str(id),
        "exp" : expire_at
    }
    return jwt.encode(
        payload , 
        JWT_SECRET_KEY,
        algorithm=ALGORITHM
    )

# 生成 64 位 refreshtoken
def create_refreshtoken() -> str :
    return secrets.token_hex(32)

# hash 处理 refreshtoken
def hash_refreshtoken(refreshtoken) -> str : 
    return hashlib.sha256(refreshtoken.encode("utf-8")).hexdigest()

def get_refreshtoken_expire_at() -> datetime :
    return datetime.now(timezone.utc) + timedelta(
        hours=REFRESH_TOKEN_EXPIRE_HOURS
    )
