from fastapi import APIRouter , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.auth_models import User
from app.models.project_models import Project , TechTag , Project_TechTag
from app.schemas.project_schemas import ProjectItem , DetailedProjectItem , TechTagItem , ProjectCreate
from app.dependencies.auth_dependencies import require_admin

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
    ).scalars().all()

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

@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT
)
def create_project(
    data : ProjectCreate,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    project = db.execute(
        select(Project).where(Project.title == data.title)
    ).scalar_one_or_none()

    if project is not None :
        raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="Title Existed")
    
    project = Project(
        title = data.title,
        summary = data.summary,
        description = data.description,
        source_url = data.source_url,
        demo_url = data.demo_url,
        is_completed = data.is_completed,
        progress_note = data.progress_note,
        is_public = data.is_public
    )

    db.add(project)
    db.flush()

    taglist = []
    for tag in data.techtags :
        techtag = db.execute(
            select(TechTag).where(TechTag.name == tag)
        ).scalar_one_or_none()

        if techtag is None :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Tag Not Found")

        # 检测重复
        if tag not in taglist :
            taglist.append(tag)
        else :
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT , detail="Tag Repetition")

    for tag in data.techtags :
        techtag = db.execute(
            select(TechTag).where(TechTag.name == tag)
        ).scalar_one_or_none()

        project_techtag = Project_TechTag(
            project_id = project.id,
            techtag_id = techtag.id
        )

        db.add(project_techtag)
        
    db.commit()
    
    return












def _get_project_techtags(project: Project) -> list[TechTagItem]:
    techtags = []
    for association in project.project_techtags:
        techtags.append(TechTagItem(
            id = association.techtag.id,
            name = association.techtag.name,
        ))
    return techtags