from pydantic import BaseModel , ConfigDict
from datetime import datetime

class CreateEssayRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    title : str
    content : str
    is_public : bool

class ModifyEssayRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    title : str
    content : str
    is_public : bool

class GetPublicEssayListItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    created_at : datetime
    updated_at : datetime

class GetPublicDetailedEssay(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    content : str
    created_at : datetime
    updated_at : datetime

class GetCompletedEssayListItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    is_public : bool
    created_at : datetime
    updated_at : datetime

class GetCompletedDetailedEssay(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    content : str
    is_public : bool
    created_at : datetime
    updated_at : datetime

class LinkItem(BaseModel) :
    alt : str
    link : str
    status : str # Configured , External , PendingUpload
    picture_id : int | None

class GetEssayLinkInfo(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    content : str
    links : list[LinkItem]