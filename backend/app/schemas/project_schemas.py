from datetime import datetime
from pydantic import BaseModel , ConfigDict

class ProjectPictureItem(BaseModel) :
    id : int
    is_cover : bool

class GetPublicProjectsResponseItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    summary : str
    is_completed : bool
    created_at : datetime
    updated_at : datetime
    project_techtags : list[str]

class GetPublicDetailedProjectResponse(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    summary : str
    description : str | None
    source_url : str | None
    demo_url : str | None
    is_completed : bool
    progress_note : str | None
    created_at : datetime
    updated_at : datetime
    project_techtags : list[str]
    pictures : list[ProjectPictureItem]

class CreateProjectRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    title : str
    summary : str
    description : str | None = None
    source_url : str | None = None
    demo_url : str | None = None
    is_completed : bool
    is_public : bool
    progress_note : str | None = None
    techtags : list[str]

class ModifyProjectRequest(CreateProjectRequest) :
    pass

class GetPrivateProjectsResponseItem(GetPublicProjectsResponseItem) :
    is_public : bool

class GetPrivateDetailedProjectResponse(GetPublicDetailedProjectResponse) :
    is_public : bool

class CreateTechTagRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    name : str

class GetTechTagsResponseItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    name : str

class PatchTechTagRequest(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    name : str