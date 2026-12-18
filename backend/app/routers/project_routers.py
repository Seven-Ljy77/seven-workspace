from fastapi import APIRouter , Depends , HTTPException , status , UploadFile , File
from fastapi.security import HTTPAuthorizationCredentials , HTTPBearer
from fastapi.responses import FileResponse
from sqlalchemy import select , text , func
from sqlalchemy.orm import Session
from uuid import uuid4
from pathlib import Path
from datetime import datetime , timezone

from app.database import get_db
from app.models.auth_models import User
from app.models.project_models import Project , TechTag , Project_TechTag , ProjectPic
from app.utils.picture_utils import check_image_format , check_picture_size , save_clean_picture , save_thumbnail
from app.schemas.project_schemas import (
    GetPublicProjectsResponseItem , 
    GetPublicDetailedProjectResponse , 
    CreateProjectRequest , 
    ModifyProjectRequest , 
    GetPrivateProjectsResponseItem , 
    GetPrivateDetailedProjectResponse ,
    CreateTechTagRequest , 
    GetTechTagsResponseItem ,
    PatchTechTagRequest , 
    ProjectPictureItem
)
from app.dependencies.auth_dependencies import require_admin , get_current_user

pathroot = Path(__file__).resolve().parent / "../../uploads/project"
pathroot = pathroot.resolve()

router = APIRouter(
    prefix="/api/project",
    tags=["project"]
)

@router.get(
    "/public",
    response_model=list[GetPublicProjectsResponseItem]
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

        projectitem = GetPublicProjectsResponseItem (
            id = project.id,
            title = project.title,
            summary = project.summary,
            is_completed = project.is_completed,
            created_at = project.created_at,
            updated_at = project.updated_at,
            project_techtags = techtags,
        )
        projectitems.append(projectitem)

    return projectitems

@router.get(
    "/public/{project_id}",
    response_model=GetPublicDetailedProjectResponse
)
def get_public_detailed_project(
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
    detailedprojectitem = GetPublicDetailedProjectResponse (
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
        project_techtags = techtags,
        pictures = [ProjectPictureItem(id=pic.id , is_cover=pic.is_cover) for pic in project.projectpics]
    )
    
    return detailedprojectitem

@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT
)
def create_project(
    data : CreateProjectRequest,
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

@router.put(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def modify_project(
    project_id : int,
    data : ModifyProjectRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    project = db.execute(
        select(Project).where(Project.id == project_id)
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Found")

    # 检查新标题是否已经存在
    project_queryed_by_title = db.execute(
        select(Project).where(Project.title == data.title , Project.id != project_id)
    ).scalar_one_or_none()

    if project_queryed_by_title is not None :
        raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="New Title Existed")

    project.title = data.title
    project.summary = data.summary
    project.description = data.description
    project.source_url = data.source_url
    project.demo_url = data.demo_url
    project.is_completed = data.is_completed
    project.progress_note = data.progress_note
    project.is_public = data.is_public

    db.flush()

    # 需要先删除旧关联
    db.execute(text(
        f"delete from project_techtags where project_id = {project_id}"
    ))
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

@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_project(
    project_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db) 
) :
    project = db.execute(
        select(Project).where(Project.id == project_id)
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Found")

    pics = db.execute(select(ProjectPic).where(ProjectPic.project_id == project_id)).scalars().all()
    paths = []

    for pic in pics :
        paths.append((pathroot / "picture" / pic.path).resolve())
        paths.append((pathroot / "thumbnail" / pic.thumb_path).resolve())

    db.delete(project)
    db.commit()

    for path in paths :
        try :
            path.unlink(missing_ok=True)
        except OSError :
            pass

    return

@router.get(
    "/private",
    response_model=list[GetPrivateProjectsResponseItem]
)
def get_private_projects(
    db : Session = Depends(get_db),
    _ : User = Depends(require_admin)
) :
    projects = db.execute(
        select(Project)
    ).scalars().all()

    projectitems = []

    for project in projects :
        techtags = _get_project_techtags(project)

        projectitem = GetPrivateProjectsResponseItem (
            id = project.id,
            title = project.title,
            summary = project.summary,
            is_completed = project.is_completed,
            project_techtags = techtags,
            is_public = project.is_public,
            created_at = project.created_at,
            updated_at = project.updated_at
        )
        projectitems.append(projectitem)

    return projectitems

@router.get(
    "/private/{project_id}",
    response_model=GetPrivateDetailedProjectResponse
)
def get_private_detailed_project(
    project_id : int,
    db : Session = Depends(get_db),
    _ : User = Depends(require_admin)
) :
    project = db.execute(
        select(Project).where(
            Project.id == project_id
        )
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Found")

    techtags = _get_project_techtags(project)
    detailedprojectitem = GetPrivateDetailedProjectResponse (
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
        project_techtags = techtags,
        is_public = project.is_public,
        pictures = [ProjectPictureItem(id=pic.id , is_cover=pic.is_cover) for pic in project.projectpics]
    )

    return detailedprojectitem

@router.get(
    "/techtag",
    response_model=list[GetTechTagsResponseItem]
)
def get_techtags(
    db : Session = Depends(get_db)
) :
    return db.execute(select(TechTag)).scalars().all()

@router.post(
    "/techtag",
    status_code=status.HTTP_204_NO_CONTENT
)
def create_techtag(
    data : CreateTechTagRequest,
    db : Session = Depends(get_db) ,
    _ : User = Depends(require_admin)
) :
    techtag = db.execute(
        select(TechTag).where(TechTag.name == data.name)
    ).scalar_one_or_none()

    if techtag is not None :
        raise HTTPException(status_code=status.HTTP_409_CONFLICT , detail="TechTag Existed")

    techtag = TechTag(
        name = data.name
    )

    db.add(techtag)
    db.commit()

    return

@router.delete(
    "/techtag/{techtag_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_techtag(
    techtag_id : int,
    db : Session = Depends(get_db),
    _ : User = Depends(require_admin)
) :
    techtag = db.execute(
        select(TechTag).where(TechTag.id == techtag_id)
    ).scalar_one_or_none()

    if techtag is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="TechTag Not Found")

    db.delete(techtag)
    db.commit()

    return

@router.patch(
    "/techtag/{techtag_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def patch_techtag(
    techtag_id : int,
    data : PatchTechTagRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    techtag = db.execute(
        select(TechTag).where(TechTag.id == techtag_id)
    ).scalar_one_or_none()

    if techtag is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="TechTag Not Found")

    existing = db.execute(
        select(TechTag).where(
            TechTag.name == data.name,
            TechTag.id != techtag_id,
        )
    ).scalar_one_or_none()

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="TechTag Existed",
        )

    techtag.name = data.name
    db.commit()

    return

@router.post(
    "/{project_id}/picture",
    status_code=status.HTTP_204_NO_CONTENT
)
def upload_project_picture(
    project_id : int,
    picture : UploadFile = File(...),
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    project = db.execute(
        select(Project).where(Project.id == project_id)
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project Not Exists"
        )

    check_picture_size(picture)

    extension = check_image_format(picture) # 后缀名
    picture_filename = uuid4().hex + extension
    thumbnail_filename = uuid4().hex + ".webp"

    pictureroot = (pathroot / "picture").resolve()
    thumbnailroot = (pathroot / "thumbnail").resolve()
    pictureroot.mkdir(parents=True , exist_ok=True)
    thumbnailroot.mkdir(parents=True , exist_ok=True)

    target_picture_path = pictureroot / picture_filename
    target_picture_path = target_picture_path.resolve()
    target_thumbnail_path = thumbnailroot / thumbnail_filename
    target_thumbnail_path = target_thumbnail_path.resolve()

    try:
        save_clean_picture(target_picture_path , picture , extension)
        save_thumbnail(target_thumbnail_path , picture)

        projectpic = ProjectPic(
            path = picture_filename,
            thumb_path = thumbnail_filename,
            project_id = project_id,
            is_cover = False
        )

        result = db.execute(
            select(ProjectPic.id).where(ProjectPic.project_id == project_id).limit(1)
        ).scalar_one_or_none()

        if result is None :
            projectpic.is_cover = True

        db.add(projectpic)

        project.updated_at = datetime.now(timezone.utc)
        db.commit()
    except Exception:
        try :
            db.rollback()
        finally :
            target_picture_path.unlink(missing_ok=True)
            target_thumbnail_path.unlink(missing_ok=True)
        raise

@router.patch(
    "/{project_id}/picture/{picture_id}/cover",
    status_code=status.HTTP_204_NO_CONTENT
)
def set_cover(
    project_id : int,
    picture_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    project = db.execute(
        select(Project).where(Project.id == project_id)
    ).scalar_one_or_none()

    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Exists")

    projectpic = db.execute(
        select(ProjectPic).where(ProjectPic.id == picture_id , ProjectPic.project_id == project_id)
    ).scalar_one_or_none()

    if projectpic is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    db.execute(
        text(f"UPDATE projectpics SET is_cover = FALSE WHERE project_id = {project_id}")
    )
    db.execute(
        text(f"UPDATE projectpics SET is_cover = TRUE WHERE project_id = {project_id} AND id = {picture_id}")
    )

    project.updated_at = datetime.now(timezone.utc)
    db.commit()

    return
        
@router.delete(
    "/{project_id}/picture/{picture_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_picture(
    project_id : int,
    picture_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    project = db.execute(select(Project).where(Project.id == project_id)).scalar_one_or_none()
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Exists")
    picture = db.execute(select(ProjectPic).where(ProjectPic.id == picture_id , ProjectPic.project_id == project_id)).scalar_one_or_none()
    if picture is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    picture_path = (pathroot / "picture" / picture.path).resolve()
    thumbnail_path = (pathroot / "thumbnail" / picture.thumb_path).resolve()

    if picture.is_cover :
        min_id_pic = db.execute(
            select(ProjectPic)
            .where(ProjectPic.project_id == project_id , ProjectPic.id != picture_id)
            .order_by(ProjectPic.id.asc())
            .limit(1)
        ).scalar_one_or_none()
    else :
        min_id_pic = None

    project.updated_at = datetime.now(timezone.utc)
    db.delete(picture)
    db.flush()

    if min_id_pic :
        min_id_pic.is_cover = True
    db.commit()

    try :
        picture_path.unlink(missing_ok=True)
    except OSError :
        pass

    try :
        thumbnail_path.unlink(missing_ok=True)
    except OSError :
        pass

@router.get(
    "/{project_id}/cover/thumbnail"
)
def get_project_cover_thumbnail(
    project_id : int,
    credentials : HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    db : Session = Depends(get_db)
) :
    _ = _get_visible_project(project_id , db , credentials)

    pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == project_id , ProjectPic.is_cover == True)).scalar_one_or_none()
    if pic is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Cover Not Exists")

    file_path = (pathroot / "thumbnail" / pic.thumb_path).resolve()
    if not file_path.is_file() :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Cover Not Exists")

    return FileResponse(
        path=file_path,
        headers={"Cache-Control": "no-store"},
    )

@router.get(
    "/{project_id}/picture/{picture_id}"
)
def get_picture(
    project_id : int,
    picture_id : int,
    credentials : HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    db : Session = Depends(get_db)
) :
    _ = _get_visible_project(project_id , db , credentials)

    pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == project_id , ProjectPic.id == picture_id)).scalar_one_or_none()
    if pic is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    file_path = (pathroot / "picture" / pic.path).resolve()
    if not file_path.is_file() :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    return FileResponse(
        path=file_path,
        headers={"Cache-Control": "no-store"},
    )

@router.get(
    "/{project_id}/picture/{picture_id}/thumbnail"
)
def get_thumbnail(
    project_id : int,
    picture_id : int,
    credentials : HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    db : Session = Depends(get_db)
) : 
    _ = _get_visible_project(project_id , db , credentials)

    pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == project_id , ProjectPic.id == picture_id)).scalar_one_or_none()
    if pic is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    file_path = (pathroot / "thumbnail" / pic.thumb_path).resolve()
    if not file_path.is_file() :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Picture Not Exists")

    return FileResponse(
        path=file_path,
        headers={"Cache-Control": "no-store"},
    )









# ===================== 辅助函数 ========================

def _get_project_techtags(project: Project) -> list[str]:
    techtags = []
    for association in project.project_techtags:
        techtags.append(association.techtag.name)
    return techtags

def _get_visible_project(
    project_id : int,
    db : Session,
    credentials : HTTPAuthorizationCredentials | None
) -> Project :
    project = db.execute(select(Project).where(Project.id == project_id)).scalar_one_or_none()
    if project is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Project Not Exists")

    if not project.is_public :
        if credentials is None :
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                headers={
                    "WWW-Authenticate" : "Bearer"
                },
                detail="Authentication Required"
            )
        _ = require_admin(get_current_user(credentials=credentials , db=db))

    return project