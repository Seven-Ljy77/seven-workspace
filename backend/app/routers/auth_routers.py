from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth_models import User , RefreshToken
from app.database import get_db
from app.security import check_password_hash , create_accesstoken , create_refreshtoken , hash_refreshtoken , get_refreshtoken_expire_at
from app.schemas.auth_schemas import LoginRequest , LoginResponse

router = APIRouter(
    prefix="/api/auth",
    tags=["auth"]
)

@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    data : LoginRequest,
    db : Session = Depends(get_db)
) :
    user = db.execute(
        select(User).where(User.username == data.username)
    ).scalar_one_or_none()

    if user is None or not check_password_hash(data.password , user.hashed_password)  :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="Username or Password Wrong")

    access_token = create_accesstoken(user.id)
    refresh_token = create_refreshtoken()

    payload = LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )

    refreshtoken = RefreshToken(
        hashed_refreshtoken = hash_refreshtoken(refresh_token),
        user_id = user.id,
        expire_at = get_refreshtoken_expire_at()
    )

    db.add(refreshtoken)
    db.commit()

    return payload