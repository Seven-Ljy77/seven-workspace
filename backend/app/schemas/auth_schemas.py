from pydantic import BaseModel , ConfigDict

class LoginRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    password: str

class LoginResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    access_token : str
    refresh_token : str
    token_type : str = "Bearer"

class RefreshRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    refresh_token : str

class RefreshResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    access_token : str
    token_type : str = "Bearer"

class LogoutRequest(BaseModel) :
    refresh_token : str