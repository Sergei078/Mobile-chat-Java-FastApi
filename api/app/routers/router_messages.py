from fastapi import Depends, APIRouter
from api.app.database.database_user import  get_messages, set_messages, get_user_id_username, get_participants_chats, get_first_name
from api.app.schemes.schemes import User, Messages
from api.app.dependencies.dependency import checking_current_user
from api.app.database.db_helper import get_session
from dotenv import load_dotenv
from sqlalchemy.orm import Session

load_dotenv()

router = APIRouter(tags=["Сообщения"])

@router.get("/messages/{chat_id}", description="выводит список сообщений для чата",
            dependencies=[Depends(checking_current_user)])
def search_messages_users(
        chat_id: int,
        db: Session = Depends(get_session)):

    message = get_messages(db, chat_id)
    if message:
        return message
    return None

@router.get("/first-name/{chat_id}")
def first_message_user(
        chat_id: int,
        current_uer: User = Depends(checking_current_user),
        db: Session = Depends(get_session),
):
    id_current_user = get_user_id_username(db, current_uer.username)
    participants = get_participants_chats(db, chat_id)
    participants.remove(id_current_user)
    return get_first_name(db, participants[0])




@router.post("/add_message", dependencies=[Depends(checking_current_user)])
def add_message(
        data: Messages,
        db: Session = Depends(get_session),
):
    id_user = get_user_id_username(db, data.sender)
    message = set_messages(db, data.chat_id, id_user, data.type_message, data.send_time, data.message_read, data.message)
    if message:
        return {'status': True}
    return {'status': False}






