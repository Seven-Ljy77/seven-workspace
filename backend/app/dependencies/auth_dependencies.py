from fastapi import Depends , HTTPException , status
from fastapi.security import HTTPAuthorizationCredentials , HTTPBearer
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError
import os
from dotenv import load_dotenv
from sqlalchemy import select

from app.database import get_db
from app.models.auth_models import User

load_dotenv()
JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = os.environ["ALGORITHM"]

def get_current_user(
    credentials : HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db : Session = Depends(get_db)
) :
    try :
        data = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        uid = data.get("sub")
        if uid is None :
            raise ValueError()

        uid = int(uid)

        user = db.execute(
            select(User).where(User.id == uid)
        ).scalar_one_or_none()

        if user is None :
            raise ValueError()

        return user
    except (InvalidTokenError , ValueError , TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token",
            headers={
                "WWW-Authenticate" : "bearer"
            }
        )

def require_admin(
    current_user : User = Depends(get_current_user)
) :
    if not current_user.is_admin :
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not Authorized"
        )

    return current_user