from datetime import datetime , timezone
from sqlalchemy import ForeignKey , UniqueConstraint , String , DateTime , Boolean , Text , Integer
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

    # 创建时间与更新时间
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

    project_techtags : Mapped[list["Project_TechTag"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

class TechTag(Base) :
    __tablename__ = "techtags"

    id : Mapped[int] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(String(127) , nullable=False , unique=True)

    project_techtags : Mapped[list["Project_TechTag"]] = relationship(
        back_populates="tag",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

class Project_TechTag(Base) :
    __tablename__ = "project_techtags"
    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "techtag_id",
            name="uq_project_techtag_pair",
        ),
    )

    id : Mapped[int] = mapped_column(primary_key=True)
    project_id : Mapped[int] = mapped_column(Integer , ForeignKey("projects.id" , ondelete="CASCADE"))
    techtag_id : Mapped[int] = mapped_column(Integer , ForeignKey("techtags.id" , ondelete="CASCADE"))

    project : Mapped[Project] = relationship(back_populates="project_techtags")
    tag : Mapped[TechTag] = relationship(back_populates="project_techtags")