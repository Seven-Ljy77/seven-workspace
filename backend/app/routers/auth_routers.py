from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime , timezone

from app.models.auth_models import User , RefreshToken
from app.database import get_db
from app.security import (
    check_password_hash , 
    hash_password , 
    create_accesstoken , 
    create_refreshtoken , 
    hash_refreshtoken , 
    get_refreshtoken_expire_at
)
from app.schemas.auth_schemas import (
    LoginRequest , 
    LoginResponse , 
    RefreshRequest , 
    RefreshResponse , 
    LogoutRequest , 
    RegisterRequest , 
    GetMeResponse , 
    ModifyUserAdminRequest , 
    GetUsersResponseItem
)
from app.dependencies.auth_dependencies import get_current_user , require_admin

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

@router.post(
    "/refresh",
    response_model=RefreshResponse
)
def refresh(
    data : RefreshRequest,
    db : Session = Depends(get_db)
) :
    httpexception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh Token 无效",
        headers={
            "WWW-Authenticate" : "Bearer"
        }
    )
    
    hashed_refreshtoken = hash_refreshtoken(data.refresh_token)

    refreshtoken = db.execute(
        select(RefreshToken).where(RefreshToken.hashed_refreshtoken == hashed_refreshtoken)
    ).scalar_one_or_none()

    if refreshtoken is None or not refreshtoken.is_active or refreshtoken.expire_at <= datetime.now(timezone.utc) :
        raise httpexception

    user = db.execute(
        select(User).where(User.id == refreshtoken.user_id)
    ).scalar_one_or_none()

    if user is None :
        raise httpexception

    access_token = create_accesstoken(refreshtoken.user_id)

    payload = RefreshResponse(
        access_token=access_token
    )

    return payload

@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT
)
def logout(
    data : LogoutRequest , 
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
) :
    httpexception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh Token 无效",
        headers={
            "WWW-Authenticate" : "Bearer"
        }
    )
    
    hashed_refreshtoken = hash_refreshtoken(data.refresh_token)

    refreshtoken = db.execute(
        select(RefreshToken).where(RefreshToken.hashed_refreshtoken == hashed_refreshtoken)
    ).scalar_one_or_none()

    if refreshtoken is None or not refreshtoken.is_active or refreshtoken.expire_at <= datetime.now(timezone.utc) :
        raise httpexception

    user = db.execute(
        select(User).where(User.id == refreshtoken.user_id)
    ).scalar_one_or_none()

    if user is None :
        raise httpexception

    if not user == current_user :
        raise httpexception

    refreshtoken.is_active = False
    db.commit()

    return

@router.post(
    "/register",
    status_code=status.HTTP_204_NO_CONTENT
)
def register(
    data : RegisterRequest,
    db : Session = Depends(get_db)
) :
    user = db.execute(
        select(User).where(User.username == data.username)
    ).scalar_one_or_none()

    if user is not None :
        raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="User Existed")

    user = User(
        username = data.username,
        hashed_password = hash_password(data.password)
    )

    db.add(user)
    db.commit()

    return

@router.get(
    "/users/me",
    response_model=GetMeResponse
)
def get_me(
    user : User = Depends(get_current_user)
) :
    return user

@router.patch(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def modify_user_admin(
    user_id : int,
    data : ModifyUserAdminRequest , 
    current_user : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()

    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="User Not Found")

    if user.id == current_user.id : 
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN , detail="Could Not Change Your Own Admin Status")

    user.is_admin = data.is_admin
    db.commit()

    return

@router.get(
    "/users",
    response_model=list[GetUsersResponseItem]
)
def get_users(
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    return db.execute(
        select(User)
    ).scalars().all()

@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_user(
    user_id : int,
    current_user : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()

    if user is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="User Not Found")

    if user.id == current_user.id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN , detail="Could Not Delete Yourself")

    db.delete(user)
    db.commit()

    return
