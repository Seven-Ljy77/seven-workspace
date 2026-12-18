from datetime import datetime , timezone
from uuid import uuid4
from pathlib import Path
from urllib.parse import urlsplit
from fastapi import APIRouter , Depends , HTTPException , status , Form , File , UploadFile , Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.auth_models import User
from app.models.essay_models import Essay , EssayPic
from app.dependencies.auth_dependencies import require_admin , get_current_user
from app.schemas.essay_schemas import (
    CreateEssayRequest ,
    ModifyEssayRequest ,
    GetPublicEssayListItem ,
    GetPublicDetailedEssay ,
    GetCompletedEssayListItem ,
    GetCompletedDetailedEssay ,
    GetEssayLinkInfo
)
from app.utils.markdown_utils import extract_images_from_md
from app.utils.picture_utils import check_picture_size , check_image_format , save_picture

pathroot = Path(__file__).resolve().parent / "../../uploads/essay"
pathroot = pathroot.resolve()

router = APIRouter(
    prefix="/api/essay",
    tags=["essay"]
)

@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT
)
def create_essay(
    data : CreateEssayRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    essay = Essay(
        title = data.title,
        content = data.content,
        is_public = data.is_public
    )

    db.add(essay)
    db.commit()

    return

@router.put(
    "/{essay_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def modify_essay(
    essay_id : int,
    data : ModifyEssayRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    essay.title = data.title
    essay.content = data.content
    essay.is_public = data.is_public
    db.commit()

    return

@router.delete(
    "/{essay_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_essay(
    essay_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    linked_pictures = db.execute(
        select(EssayPic).where(EssayPic.essay_id == essay_id)
    ).scalars().all()

    linked_picture_paths = [pic.path for pic in linked_pictures]
    
    db.delete(essay)
    db.commit()

    for path in linked_picture_paths :
        target_path = pathroot / str(path)
        target_path = target_path.resolve()

        try : 
            target_path.unlink(missing_ok=True)
        except OSError :
            pass

    return

@router.get(
    "/private",
    response_model=list[GetCompletedEssayListItem]
)
def get_completed_essay_list(
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    essays = db.execute(
        select(Essay)
    ).scalars().all()

    return essays

@router.get(
    "/private/{essay_id}",
    response_model=GetCompletedDetailedEssay
)
def get_completed_detailed_essay(
    essay_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    return essay

@router.get(
    "",
    response_model=list[GetPublicEssayListItem]
)
def get_public_essay_list(
    db : Session = Depends(get_db)
) :
    essays = db.execute(
        select(Essay).where(Essay.is_public == True)
    ).scalars().all()

    return essays

@router.get(
    "/{essay_id}",
    response_model=GetPublicDetailedEssay
)
def get_public_detailed_essay(
    essay_id : int,
    db : Session = Depends(get_db)
) :
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None or not essay.is_public :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    return essay

@router.get(
    "/{essay_id}/picture",
    response_model=GetEssayLinkInfo,
)
def get_essay_link_info(
    essay_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :

    """
    这个接口会返回一篇 markdown 中的所有 ![]() 图片链接 , 并返回每个图片链接的图片状态 :
        1. Configured : 图片已经配置完毕，可以通过请求服务器接口直接得到
        2. PendingUpload : 图片未配置，需要管理员上传
        3. External : url 为外部公网链接，不需要配置图片
    虽然每个 ![]() 会返回一个状态，但是支持管理员对任意 ![]() 配置图片 (下一个接口 configure_picture)
    不论是公网链接，还是已经配置好图片、未配置图片的 ![]() , 管理员都可以上传图片并覆盖之前的旧图片 (如果有)

    只要管理员上传了图片，就会重新生成 ![]() 用对应接口替换原先的链接内容

    注意：只有配置为 Configured 的 ![]() 才会返回 picture_id 字段，用于前端请求获取预览图，或是调用删除接口使用的 picture_id
    """
    
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    payload = {
        "id" : essay.id,
        "title" : essay.title,
        "content" : essay.content,
        "links" : []
    }

    for dic in extract_images_from_md(essay.content) :
        alt = dic["alt"]
        link = dic["link"]

        item = {
            "alt" : alt,
            "link" : link,
            "status" : "PendingUpload",
            "picture_id" : None
        }

        pic_id = _get_essaypic_id(essay.id , link)
        if pic_id is not None : # 为本站 API 请求路径
            pic = db.execute(
                select(EssayPic).where(
                    EssayPic.essay_id == essay.id ,
                    EssayPic.id == pic_id
                )
            ).scalar_one_or_none()

            if pic is None :
                item["status"] = "PendingUpload"
                item["picture_id"] = None
            else :
                item["status"] = "Configured"
                item["picture_id"] = pic.id

        elif _is_external_url(link) :   # 外部公网 URL
            item["status"] = "External"
            item["picture_id"] = None
        else :                          # 本地路径 & 不合法路径
            item["status"] = "PendingUpload"
            item["picture_id"] = None

        payload["links"].append(item)

    return payload

@router.post(
    "/{essay_id}/picture",
    status_code=status.HTTP_204_NO_CONTENT
)
def configure_picture(
    essay_id: int,
    alt: str = Form(...),
    link: str = Form(...),
    picture: UploadFile = File(...),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) :

    """
    这个接口用于管理员给 markdown 文章中的 ![]() 配置图片
    不论是公网链接，还是已经配置好图片、未配置图片的 ![]() , 管理员都可以上传图片并覆盖之前的旧图片 (如果有)
    只要管理员上传了图片，就会重新生成 ![]() 用对应接口替换原先的链接内容
    """
    
    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    if not alt or not link or f"![{alt}]({link})" not in essay.content :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Link Not Existed"
        )

    # 如果已经配置过了图片，则链接应该是请求接口形式，找到旧图片索引的 orm 对象
    old_pic = None
    old_pic_path = ""
    old_pic_id = _get_essaypic_id(essay_id , link)
    if old_pic_id is not None :
        old_pic = db.execute(
            select(EssayPic).where(
                EssayPic.essay_id == essay_id ,
                EssayPic.id == old_pic_id
            )
        ).scalar_one_or_none()

        if old_pic is not None :
            old_pic_path = pathroot / old_pic.path
            old_pic_path = old_pic_path.resolve()

    check_picture_size(picture)

    extension = check_image_format(picture)

    # 随机文件名
    filename = uuid4().hex + extension

    """
    计算图片存储路径

    Path(__file__)          当前文件所在路径
    .resolve()              解析并整理为绝对路径
    .parent()               返回当前文件所在目录的路径
    / "../../uploads/essay"  路径拼接
    """
    target_path = pathroot / filename
    
    pathroot.mkdir(parents=True, exist_ok=True)
    save_picture(target_path , picture)

    # 这里必须用 try except 是因为涉及到了磁盘写入
    # 如果文件写入成功，但数据库写入失败，会导致文件失去索引从而无法删除
    try :
        pic = EssayPic(
            path = filename,
            essay_id = essay.id
        )

        db.add(pic)
        db.flush()

        essay.content = essay.content.replace(f"![{alt}]({link})" , f"![{alt}](/api/essay/{essay_id}/picture/{pic.id})")

        if old_pic is not None :
            db.delete(old_pic)

        db.commit()
    except Exception:
        try:
            db.rollback()
        finally:
            target_path.unlink(missing_ok=True)
        raise

    # 提交成功后，如果旧文件存在，则删除
    if old_pic is not None :
        try :
            old_pic_path.unlink(missing_ok=True)
        except OSError :
            pass

    return

@router.delete(
    "/{essay_id}/picture/{picture_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_configured_picture(
    essay_id : int,
    picture_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    """
    删除对应文章的对应图片在磁盘中的对应文件，以及对应表索引
    """

    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    pic = db.execute(
        select(EssayPic).where(EssayPic.id == picture_id , EssayPic.essay_id == essay_id)
    ).scalar_one_or_none()

    if pic is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Not Existed"
        )

    pic_path = pathroot / pic.path
    pic_path = pic_path.resolve()

    db.delete(pic)
    essay.updated_at = datetime.now(timezone.utc)
    db.commit()

    try :
        pic_path.unlink(missing_ok=True)
    except OSError :
        pass

    return

@router.get(
    "/{essay_id}/picture/{picture_id}",
)
def get_picture(
    essay_id : int,
    picture_id : int,
    credentials : HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),  # 可选 Bearer 认证
    db: Session = Depends(get_db)
) :

    """
    根据请求路径返回对应图片，如果图片所属文章不公开则需要携带管理员 Token

    Request 用于获取当次请求头
    """

    essay = db.execute(
        select(Essay).where(Essay.id == essay_id)
    ).scalar_one_or_none()

    if essay is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Essay Not Existed"
        )

    if not essay.is_public :
        if credentials is None :
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                headers={
                    "WWW-Authenticate" : "Bearer"
                },
                detail="Authentication Required"
            )
        _ = require_admin(get_current_user(credentials=credentials , db=db))

    pic = db.execute(
        select(EssayPic).where(EssayPic.id == picture_id , EssayPic.essay_id == essay_id)
    ).scalar_one_or_none()

    if pic is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Not Existed"
        )

    pic_path = pathroot / pic.path
    pic_path = pic_path.resolve()

    if not pic_path.is_file() :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Not Existed"
        )

    return FileResponse(
        path=pic_path,
        headers={"Cache-Control": "no-store"},
    )








# ==============================================================

def _is_external_url(link: str) -> bool:
    """
    判断一个 url 是否是公网 url
    """
    try:
        parsed = urlsplit(link.strip())
        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname is not None
        )
    except ValueError:
        return False

def _get_essaypic_id(essay_id : int , link : str) -> int | None :
    """
    判断一个 url 是否是本站图片接口
    如果是的话，返回图片 id ，否则返回 None
    """
    prefix = f"/api/essay/{essay_id}/picture/"
    link = link.strip()
    if link.startswith(prefix) and link.removeprefix(prefix).isdigit() :
        return int(link.removeprefix(prefix))
    return None

# ==============================================================
