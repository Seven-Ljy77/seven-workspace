from datetime import datetime , timezone
from sqlalchemy import ForeignKey , String , DateTime , Boolean , Text
from sqlalchemy.orm import Mapped , mapped_column

from app.database import Base

class User(Base) :
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True)
    username : Mapped[str] = mapped_column(String(63) , nullable=False , unique=True)
    hashed_password : Mapped[str] = mapped_column(String(255) , nullable=False)
    is_admin : Mapped[bool] = mapped_column(Boolean , default=False , nullable=False)
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True) ,
        default=lambda : datetime.now(timezone.utc) ,
        nullable=False
    )

class RefreshToken(Base) :
    __tablename__ = "refreshtokens"

    id : Mapped[int] = mapped_column(primary_key=True)
    hashed_refreshtoken : Mapped[str] = mapped_column(Text , unique=True , nullable=False)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id" , ondelete="CASCADE") , nullable=False)
    expire_at : Mapped[datetime] = mapped_column(DateTime(timezone=True) , nullable=False)
    is_active : Mapped[bool] = mapped_column(Boolean , nullable=False , default=True)