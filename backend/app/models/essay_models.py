from datetime import datetime , timezone
from sqlalchemy import ForeignKey , String , DateTime , Boolean , Text , Integer
from sqlalchemy.orm import Mapped , mapped_column , relationship

from app.database import Base

class Essay(Base) :
    __tablename__ = "essays"

    id : Mapped[int] = mapped_column(primary_key=True)
    title : Mapped[str | None] = mapped_column(String(255) , nullable=True , unique=True)

    content : Mapped[str] = mapped_column(Text , nullable=False)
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

    essaypics : Mapped[list["EssayPic"]] = relationship(
        back_populates="essay",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

class EssayPic(Base) :
    __tablename__ = "essaypics"

    id : Mapped[int] = mapped_column(primary_key=True)
    path : Mapped[str] = mapped_column(String(255), nullable=False , unique=True)
    essay_id : Mapped[int] = mapped_column(Integer , ForeignKey("essays.id" , ondelete="CASCADE") , nullable=False)

    essay : Mapped[Essay] = relationship(back_populates="essaypics")