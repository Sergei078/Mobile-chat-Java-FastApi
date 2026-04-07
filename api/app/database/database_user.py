

from sqlalchemy.orm import Session

from api.app.database.models.model_user import UserBase, ChatsBase, MessagesBase
from api.app.schemes.schemes import User, ChatsResponse, ChatsSearchResponse
from sqlalchemy import select, or_, and_, desc, update


def add_user(db: Session, username: str, first_name: str,  password: str) -> bool:
    try:
        user = UserBase(
            username=username,
            first_name=first_name,
            hashed_password=password
        )
        db.add(user)
        db.commit()
        return True
    except:
        return False

def get_find_user(db: Session, username: str) -> UserBase:
    query = (
        select(UserBase)
        .where(UserBase.username == username)
    )
    user = db.scalar(query)
    return user

def user_search(db: Session, username: str) -> User | None:
    query = select(UserBase).where(UserBase.username == username)
    user = db.scalar(query)
    if user is None:
        return None
    return User(username=user.username)

def all_chats(db: Session, username: str):
    user = db.scalar(
        select(UserBase).where(UserBase.username == username)
    )

    if not user:
        return None

    information_chat = db.execute(
        select(ChatsBase.id_user_1, ChatsBase.id_user_2, ChatsBase.id_chat)
        .where(
            or_(
                ChatsBase.id_user_1 == user.id_user,
                ChatsBase.id_user_2 == user.id_user
            )
        )
    ).all()

    id_users_result = []
    id_chat_result = []

    for chat in information_chat:
        if chat[0] != user.id_user:
            id_users_result.append(chat[0])
            id_chat_result.append(chat[2])
        else:
            id_users_result.append(chat[1])
            id_chat_result.append(chat[2])

    users = db.execute(
        select(UserBase.id_user, UserBase.first_name)
        .where(UserBase.id_user.in_(id_users_result))
    ).all()

    users_map = {u.id_user: u.first_name for u in users}

    result = []

    for i, user_id in enumerate(id_users_result):

        chat_id = id_chat_result[i]

        last_message = db.execute(
            select(MessagesBase.message, MessagesBase.send_time)
            .where(MessagesBase.id_chat == chat_id)
            .order_by(desc(MessagesBase.id_message))
            .limit(1)
        ).first()

        if last_message:
            message_text = last_message[0]
            message_time = last_message[1]
        else:
            message_text = ""
            message_time = None


        result.append(
            ChatsResponse(
                first_name=users_map[user_id],
                chat_id=chat_id,
                last_message=message_text,
                time_sender=message_time

            )
        )

    return result


def chats_username(db: Session, username: str, chat_id: int):
    user = db.scalar(
        select(UserBase).where(UserBase.username == username)
    )

    if not user:
        return None

    chat = db.scalar(
        select(ChatsBase)
        .where(
            ChatsBase.id_chat == chat_id,  # Фильтруем по ID чата
            or_(
                ChatsBase.id_user_1 == user.id_user,
                ChatsBase.id_user_2 == user.id_user
            )
        )
    )

    if not chat:
        return None

    other_user_id = chat.id_user_2 if chat.id_user_1 == user.id_user else chat.id_user_1
    other_user = db.get(UserBase, other_user_id)

    if not other_user:
        return None

    return ChatsSearchResponse(
        first_name=str(other_user.first_name),
        chat_id=chat_id,
        username=str(other_user.username),
    )


def search_chats(db: Session, sender_username: str, recipient_username: str):

    user1 = db.scalar(
        select(UserBase).where(UserBase.username == sender_username)
    )
    user2 = db.scalar(
        select(UserBase).where(UserBase.username == recipient_username)
    )

    if user1 and user2:
        query = (
            select(ChatsBase.id_chat)
            .where(
                or_(
                    and_(
                        ChatsBase.id_user_1 == user1.id_user,
                        ChatsBase.id_user_2 == user2.id_user
                    ),
                    and_(
                        ChatsBase.id_user_1 == user2.id_user,
                        ChatsBase.id_user_2 == user1.id_user
                    )
                )
            )
        )
        chats = db.scalar(query)
        if chats:
            return chats
    return False

def create_chats(db: Session, sender_username: str, recipient_username: str):
    try:

        user1 = db.scalar(
            select(UserBase).where(UserBase.username == sender_username)
        )
        user2 = db.scalar(
            select(UserBase).where(UserBase.username == recipient_username)
        )

        chats = ChatsBase(
            id_user_1=user1.id_user,
            id_user_2=user2.id_user,
        )
        db.add(chats)
        db.commit()
        db.refresh(chats)

        return chats.id_chat
    except:
        return False

def chat_participants(db: Session, chat_id: int):
    chat_users = db.execute(
        select(ChatsBase.id_user_1, ChatsBase.id_user_2)
        .where(ChatsBase.id_chat == chat_id)
    ).all()

    users_first_name = db.scalars(
        select(UserBase.username)
        .where(UserBase.id_user.in_(list(chat_users[0])))
    ).all()
    return list(users_first_name)

def get_messages(db: Session, chat_id: int):
    messages = db.execute(
        select(
            UserBase.username,
            MessagesBase.send_time,
            MessagesBase.message,
            MessagesBase.message_read
        )
        .join(UserBase, MessagesBase.sender == UserBase.id_user)
        .where(MessagesBase.id_chat == chat_id)
    ).mappings().all()

    result = []

    for msg in messages:
        message_data = {
            'username': msg['username'],
            'send_time': msg['send_time'],
            'message': msg['message'],
            'message_read': msg['message_read']
        }
        result.append(message_data)

    return list(result)

def set_messages(db: Session, chat_id: int, sender: int, type_message: str,
                 send_time: str, message_read: bool, messages: str):
    try:

        messages = MessagesBase(
            id_chat=chat_id,
            sender=sender,
            type=type_message,
            send_time=send_time,
            message_read=message_read,
            message=messages
        )
        db.add(messages)
        db.commit()

        return True
    except:
        return False

def get_user_id_username(db: Session, username: str):
    user = db.scalar(
        select(UserBase.id_user)
        .where(UserBase.username == username)
    )
    if user:
        return user
    return False

def get_participants_chats(db: Session, chat_id: int):
    users_participants = db.execute(
        select(ChatsBase.id_user_1, ChatsBase.id_user_2)
        .where(ChatsBase.id_chat == chat_id)
    ).all()[0]
    return list(users_participants)

def get_first_name(db: Session, id_user: int):
    user_first_name = db.scalar(
        select(UserBase.first_name)
        .where(UserBase.id_user == id_user)
    )
    return user_first_name

def set_message_read(db: Session, chat_id: int, current_user_id: int):
    db.execute(
        update(MessagesBase)
        .where(
            MessagesBase.id_chat == chat_id,
            MessagesBase.sender != current_user_id,
            MessagesBase.message_read == False
        )
        .values(message_read=True)
    )
    db.commit()