from fastapi import APIRouter , Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.project_models import Project
from app.schemas.project_schemas import ProjectItem , DetailedProjectItem , TechTagItem

router = APIRouter(
    prefix="/api/project",
    tags=["project"]
)

@router.get(
    "/public",
    response_model=list[ProjectItem]
)
def get_public_projects(
    db : Session = Depends(get_db)
) :
    projects = db.execute(
        select(Project).where(Project.is_public == True)
    ).scalars()

    ret = []

    for project in projects :
        techtags = []
        for project_techtag in project.project_techtags :
            techtags.append(TechTagItem(
                id=project_techtag.techtag.id,
                name=project_techtag.techtag.name,
            ))

        projectitem = ProjectItem (
            id = project.id,
            title = project.title,
            summary = project.summary,
            is_completed = project.is_completed,
            project_techtags = techtags
        )
        ret.append(projectitem)

    return ret