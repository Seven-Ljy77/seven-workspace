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
from app.models.note_models import Note , NotePic
from app.dependencies.auth_dependencies import require_admin , get_current_user
from app.schemas.note_schemas import (
    CreateNoteRequest ,
    ModifyNoteRequest ,
    GetPublicNoteListItem ,
    GetPublicDetailedNote ,
    GetCompletedNoteListItem ,
    GetCompletedDetailedNote ,
    GetNoteLinkInfo
)
from app.utils.markdown_utils import extract_images_from_md
from app.utils.picture_utils import check_picture_size , check_image_format , save_picture

pathroot = Path(__file__).resolve().parent / "../../uploads/note"
pathroot = pathroot.resolve()

router = APIRouter(
    prefix="/api/note",
    tags=["note"]
)

@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT
)
def create_note(
    data : CreateNoteRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    note = db.execute(
        select(Note).where(Note.title == data.title)
    ).scalar_one_or_none()

    if note is not None :
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Note Title Existed"
        )

    note = Note(
        title = data.title,
        content = data.content,
        is_public = data.is_public
    )

    db.add(note)
    db.commit()

    return

@router.put(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def modify_note(
    note_id : int,
    data : ModifyNoteRequest,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    duplicate_note = db.execute(
        select(Note).where(Note.title == data.title , Note.id != note_id)
    ).scalar_one_or_none()

    if duplicate_note is not None :
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="New Note Title Existed"
        )

    note.title = data.title
    note.content = data.content
    note.is_public = data.is_public
    db.commit()

    return

@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_note(
    note_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    linked_pictures = db.execute(
        select(NotePic).where(NotePic.note_id == note_id)
    ).scalars().all()

    linked_picture_paths = [pic.path for pic in linked_pictures]
    
    db.delete(note)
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
    response_model=list[GetCompletedNoteListItem]
)
def get_completed_note_list(
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    notes = db.execute(
        select(Note)
    ).scalars().all()

    return notes

@router.get(
    "/private/{note_id}",
    response_model=GetCompletedDetailedNote
)
def get_completed_detailed_note(
    note_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    return note

@router.get(
    "",
    response_model=list[GetPublicNoteListItem]
)
def get_public_note_list(
    db : Session = Depends(get_db)
) :
    notes = db.execute(
        select(Note).where(Note.is_public == True)
    ).scalars().all()

    return notes

@router.get(
    "/{note_id}",
    response_model=GetPublicDetailedNote
)
def get_public_detailed_note(
    note_id : int,
    db : Session = Depends(get_db)
) :
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None or not note.is_public :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    return note

@router.get(
    "/{note_id}/picture",
    response_model=GetNoteLinkInfo,
)
def get_note_link_info(
    note_id : int,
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
    
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    payload = {
        "id" : note.id,
        "title" : note.title,
        "content" : note.content,
        "links" : []
    }

    for dic in extract_images_from_md(note.content) :
        alt = dic["alt"]
        link = dic["link"]

        item = {
            "alt" : alt,
            "link" : link,
            "status" : "PendingUpload",
            "picture_id" : None
        }

        pic_id = _get_notepic_id(note.id , link)
        if pic_id is not None : # 为本站 API 请求路径
            pic = db.execute(
                select(NotePic).where(
                    NotePic.note_id == note.id ,
                    NotePic.id == pic_id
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
    "/{note_id}/picture",
    status_code=status.HTTP_204_NO_CONTENT
)
def configure_picture(
    note_id: int,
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
    
    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    if not alt or not link or f"![{alt}]({link})" not in note.content :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Link Not Existed"
        )

    # 如果已经配置过了图片，则链接应该是请求接口形式，找到旧图片索引的 orm 对象
    old_pic = None
    old_pic_path = ""
    old_pic_id = _get_notepic_id(note_id , link)
    if old_pic_id is not None :
        old_pic = db.execute(
            select(NotePic).where(
                NotePic.note_id == note_id ,
                NotePic.id == old_pic_id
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
    / "../../uploads/note"  路径拼接
    """
    target_path = pathroot / filename
    
    pathroot.mkdir(parents=True, exist_ok=True)
    save_picture(target_path , picture)

    # 这里必须用 try except 是因为涉及到了磁盘写入
    # 如果文件写入成功，但数据库写入失败，会导致文件失去索引从而无法删除
    try :
        pic = NotePic(
            path = filename,
            note_id = note.id
        )

        db.add(pic)
        db.flush()

        note.content = note.content.replace(f"![{alt}]({link})" , f"![{alt}](/api/note/{note_id}/picture/{pic.id})")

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
    "/{note_id}/picture/{picture_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_configured_picture(
    note_id : int,
    picture_id : int,
    _ : User = Depends(require_admin),
    db : Session = Depends(get_db)
) :
    """
    删除对应文章的对应图片在磁盘中的对应文件，以及对应表索引
    """

    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    pic = db.execute(
        select(NotePic).where(NotePic.id == picture_id , NotePic.note_id == note_id)
    ).scalar_one_or_none()

    if pic is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Picture Not Existed"
        )

    pic_path = pathroot / pic.path
    pic_path = pic_path.resolve()

    db.delete(pic)
    note.updated_at = datetime.now(timezone.utc)
    db.commit()

    try :
        pic_path.unlink(missing_ok=True)
    except OSError :
        pass

    return

@router.get(
    "/{note_id}/picture/{picture_id}",
)
def get_picture(
    note_id : int,
    picture_id : int,
    credentials : HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),  # 可选 Bearer 认证
    db: Session = Depends(get_db)
) :

    """
    根据请求路径返回对应图片，如果图片所属文章不公开则需要携带管理员 Token

    Request 用于获取当次请求头
    """

    note = db.execute(
        select(Note).where(Note.id == note_id)
    ).scalar_one_or_none()

    if note is None :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note Not Existed"
        )

    if not note.is_public :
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
        select(NotePic).where(NotePic.id == picture_id , NotePic.note_id == note_id)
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

def _get_notepic_id(note_id : int , link : str) -> int | None :
    """
    判断一个 url 是否是本站图片接口
    如果是的话，返回图片 id ，否则返回 None
    """
    if (
        link.strip().startswith(f"/api/note/{note_id}/picture/") and
        link.strip().removeprefix(f"/api/note/{note_id}/picture/").isdigit()
    ) :
        return int(link.strip().removeprefix(f"/api/note/{note_id}/picture/"))
    else :
        return None

# ==============================================================
