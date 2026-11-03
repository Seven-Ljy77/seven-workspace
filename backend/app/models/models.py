from datetime import datetime , timezone
from sqlalchemy import String , DateTime , Boolean , Text
from sqlalchemy.orm import Mapped , mapped_column , relationship

from app.database import Base

class User(Base) :
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)
    username : Mapped[str] = mapped_column(String(63) , nullable=False , unique=True)
    hashed_password : Mapped[str] = mapped_column(String(255) , nullable=False)
    is_admin : Mapped[bool] = mapped_column(Boolean , default=False , nullable=False)
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True) ,
        default=lambda : datetime.now(timezone.utc) ,
        nullable=False
    )

class Project(Base) :
    __tablename__ = "projects"

    id : Mapped[int] = mapped_column(primary_key=True)
    title : Mapped[str] = mapped_column(String(63) , nullable=False , unique=True)

    # 简短介绍与详细介绍，如果 description 为空，则前端可以采用和 summary 相同的内容来展示 description
    summary : Mapped[str] = mapped_column(String(127) , nullable=False)
    description : Mapped[str | None] = mapped_column(Text , nullable=True)

    # 源码链接与展示链接
    source_url : Mapped[str | None] = mapped_column(Text , nullable=True)
    demo_url : Mapped[str | None] = mapped_column(Text , nullable=True)

    # 完成状态与进展介绍     True -> 完成 , False -> 未完成
    is_completed : Mapped[bool] = mapped_column(Boolean , nullable=False)
    progress_note : Mapped[str | None] = mapped_column(String(127) , nullable=True)

    # 公开状态，默认非公开
    is_public : Mapped[bool] = mapped_column(Boolean , nullable=False , default=False)

    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True) ,
        default=lambda : datetime.now(timezone.utc) ,
        nullable=False
    )
    updated_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True) ,
        default=lambda : datetime.now(timezone.utc) ,
        onupdate=lambda : datetime.now(timezone.utc) ,
        nullable=False
    )