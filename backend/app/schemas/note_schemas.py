from pydantic import BaseModel , ConfigDict
from datetime import datetime

class CreateNoteRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    title : str
    content : str
    is_public : bool

class ModifyNoteRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    title : str
    content : str
    is_public : bool

class GetPublicNoteListItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    created_at : datetime
    updated_at : datetime

class GetPublicDetailedNote(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    content : str
    created_at : datetime
    updated_at : datetime

class GetCompletedNoteListItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    is_public : bool
    created_at : datetime
    updated_at : datetime

class GetCompletedDetailedNote(BaseModel) :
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

class GetNoteLinkInfo(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    content : str
    links : list[LinkItem]