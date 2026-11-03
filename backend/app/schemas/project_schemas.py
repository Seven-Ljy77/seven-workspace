from datetime import datetime
from pydantic import BaseModel , ConfigDict

class TechTagItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    name : str

class ProjectItem(BaseModel) :
    model_config = ConfigDict(from_attributes=True)

    id : int
    title : str
    summary : str
    is_completed : bool
    project_techtags : list[TechTagItem]

class DetailedProjectItem(BaseModel) :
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
    project_techtags : list[TechTagItem]
