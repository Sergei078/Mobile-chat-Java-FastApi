from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy import String, ForeignKey, Boolean, TIMESTAMP
import datetime



from api.app.database.base import Base


class UserBase(Base):
    __tablename__ = "users"

    id_user: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30))
    first_name: Mapped[str] = mapped_column(String(30))
    hashed_password: Mapped[str] = mapped_column(String)

class ChatsBase(Base):
    __tablename__ = "chats"

    id_chat: Mapped[int] = mapped_column(primary_key=True)
    id_user_1: Mapped[int] = mapped_column(ForeignKey(UserBase.id_user))
    id_user_2: Mapped[int] = mapped_column(ForeignKey(UserBase.id_user))
    creation_date: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP,
        default=datetime.datetime.now(),
    )

class MessagesBase(Base):
    __tablename__ = "messages"

    id_message: Mapped[int] = mapped_column(primary_key=True)
    id_chat: Mapped[int] = mapped_column(ForeignKey(ChatsBase.id_chat))
    sender: Mapped[str] = mapped_column(ForeignKey(UserBase.id_user))
    type: Mapped[str] = mapped_column(String)
    send_time: Mapped[str] = mapped_column(String)
    message_read: Mapped[bool] = mapped_column(Boolean, default=False)
    message: Mapped[str] = mapped_column(String)