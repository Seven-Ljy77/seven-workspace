from datetime import datetime , timezone
from sqlalchemy import ForeignKey , String , DateTime , Boolean , Text , Integer
from sqlalchemy.orm import Mapped , mapped_column , relationship

from app.database import Base

class Note(Base) :
    __tablename__ = "notes"

    id : Mapped[int] = mapped_column(primary_key=True)
    title : Mapped[str] = mapped_column(String(255) , nullable=False , unique=True)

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

    notepics : Mapped[list["NotePic"]] = relationship(
        back_populates="note",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

class NotePic(Base) :
    __tablename__ = "notepics"

    id : Mapped[int] = mapped_column(primary_key=True)
    path : Mapped[str] = mapped_column(String(255), nullable=False , unique=True)
    note_id : Mapped[int] = mapped_column(Integer , ForeignKey("notes.id" , ondelete="CASCADE") , nullable=False)

    note : Mapped[Note] = relationship(back_populates="notepics")