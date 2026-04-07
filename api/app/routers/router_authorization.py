from datetime import timedelta
from typing import Annotated
import os

from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.security import OAuth2PasswordRequestForm

from api.app.dependencies.dependency import user_verification, hashing_password
from api.app.schemes.schemes import Token, RegisterRequest
from api.app.authorization.token_authorization import Authorization
from api.app.database.db_helper import get_session
from api.app.database.database_user import add_user, user_search
from dotenv import load_dotenv
from sqlalchemy.orm import Session

load_dotenv()

router = APIRouter(tags=["Авторизация пользователей"])

@router.post("/login")
def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        db_session: Session = Depends(get_session)
) -> Token:
    user = user_verification(db_session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неправильный пароль или имя пользователя",
        )
    token_username = Authorization(os.getenv("SECRET_KEY"), os.getenv("ALGORITHM"))
    access_token_expires = timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
    access_token = token_username.create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)

    return Token(access_token=access_token)

@router.post("/registration")
def registration(
    data: RegisterRequest,
    db: Session = Depends(get_session)
) -> Token:

    check_user = user_search(db, data.username)
    if check_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким именем уже существует"
        )

    user = add_user(db, data.username, data.first_name, hashing_password(data.password))
    if user:
        token_username = Authorization(os.getenv("SECRET_KEY"), os.getenv("ALGORITHM"))
        access_token_expires = timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
        access_token = token_username.create_access_token(data={"sub": data.username},
                                                          expires_delta=access_token_expires
        )
        return Token(access_token=access_token)
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Произошла ошибка",
    )


