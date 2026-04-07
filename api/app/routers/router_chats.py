from typing import Annotated

from fastapi import Depends, APIRouter, HTTPException, status

from api.app.database.database_user import  all_chats, user_search, create_chats, search_chats, chats_username
from api.app.schemes.schemes import User, CreateChats, ChatsResponse
from api.app.dependencies.dependency import checking_current_user
from api.app.database.db_helper import get_session
from dotenv import load_dotenv
from sqlalchemy.orm import Session

load_dotenv()
router = APIRouter(tags=["Чаты"])

@router.get("/chats", response_model=list[ChatsResponse],
            description="Выводит сохраненные чаты текущего пользователя")
def list_chats_users(
        current_user: Annotated[User, Depends(checking_current_user)],
        session: Session = Depends(get_session)
) -> list[ChatsResponse]:
    result_chat_info = all_chats(session, current_user.username)
    if result_chat_info:
        return result_chat_info
    return [] #Возвращаем пустой список если нет чатов

@router.get("/search-chats/{recipient_username}")
def search_chat(
        current_user: Annotated[User, Depends(checking_current_user)],
        recipient_username: str,
        session: Session = Depends(get_session)
):
    chats = search_chats(session, current_user.username, recipient_username)
    if chats:
        return chats_username(session, current_user.username, chats)

    chat_id = create_chats(session, current_user.username, recipient_username)

    return chats_username(session, current_user.username, chat_id)



@router.post("/create-chat")
def create_chat_user(
        current_user: Annotated[User, Depends(checking_current_user)],
        data: CreateChats,
        session: Session = Depends(get_session),
):
    chek_chats = search_chats(session, current_user.username, data.recipient_username)
    if chek_chats:
        raise HTTPException(status_code=400, detail="Чат уже существует")
    chats = create_chats(session, current_user.username, data.recipient_username)
    if chats:
        return {"chat_id": chats}
    return False


@router.get("/user/{username}")
def search_user(
        current_user: Annotated[User, Depends(checking_current_user)],
        username: str,
        db: Session = Depends(get_session),
):
    if current_user:
        user = user_search(db, username)
        if user and user.username != current_user.username:
            return {"status": True}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",)





