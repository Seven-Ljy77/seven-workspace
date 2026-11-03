from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.project_models import Project , TechTag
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
    ).scalars().all

    projectitems = []

    for project in projects :
        techtags = _get_project_techtags(project)

        projectitem = ProjectItem (
            id = project.id,
            title = project.title,
            summary = project.summary,
            is_completed = project.is_completed,
            project_techtags = techtags
        )
        projectitems.append(projectitem)

    return projectitems

@router.get(
    "/public/{project_id}",
    response_model=DetailedProjectItem
)
def get_detailed_project(
    project_id : int,
    db : Session = Depends(get_db)
) :
    project = db.execute(
        select(Project).where(
            Project.id == project_id ,
            Project.is_public == True
        )
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Found")

    techtags = _get_project_techtags(project)
    detailedprojectitem = DetailedProjectItem (
        id = project.id,
        title = project.title,
        summary = project.summary,
        description = project.description,
        source_url = project.source_url,
        demo_url = project.demo_url,
        is_completed = project.is_completed,
        progress_note = project.progress_note,
        created_at = project.created_at,
        updated_at = project.updated_at,
        project_techtags = techtags
    )

    return detailedprojectitem

@router.get(
    "/techtag",
    response_model=list[TechTagItem]
)
def get_techtags(
    db : Session = Depends(get_db)
) :
    techtags = db.execute(
        select(TechTag)
    ).scalars().all()

    return techtags


def _get_project_techtags(project: Project) -> list[TechTagItem]:
    techtags = []
    for association in project.project_techtags:
        techtags.append(TechTagItem(
            id = association.techtag.id,
            name = association.techtag.name,
        ))
    return techtags