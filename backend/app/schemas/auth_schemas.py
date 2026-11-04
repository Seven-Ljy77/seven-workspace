from pydantic import BaseModel , ConfigDict , Field
from datetime import datetime

class LoginRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    password: str

class LoginResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    access_token : str
    refresh_token : str
    token_type : str = "bearer"

class RefreshRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    refresh_token : str

class RefreshResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    access_token : str
    token_type : str = "bearer"

class LogoutRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    refresh_token : str

class RegisterRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    username: str = Field(min_length=1, max_length=63)
    password: str = Field(min_length=1)

class GetMeResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    username : str
    is_admin : bool
    created_at : datetime

class ModifyUserAdminRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    is_admin : bool

class GetUsersResponseItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    username : str
    is_admin : bool
    created_at : datetime