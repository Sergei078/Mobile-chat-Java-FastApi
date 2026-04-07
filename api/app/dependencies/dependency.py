from typing import Annotated

from sqlalchemy.orm import Session
import bcrypt
import os

from api.app.database.database_user import get_find_user
from dotenv import load_dotenv
from api.app.authorization.token_authorization import Authorization
from fastapi.security import OAuth2PasswordBearer

from fastapi import Depends

from api.app.database.db_helper import get_session

load_dotenv()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/mobile_chat/login")


def user_verification(db: Session, username: str, password: str):
    user = get_find_user(db, username)
    if user and bcrypt.checkpw(password.encode('utf-8'), user.hashed_password.encode('utf-8')):
        return user
    return False

def hashing_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')

def checking_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_session)):
    username_decod = Authorization(os.getenv("SECRET_KEY"), os.getenv("ALGORITHM"))
    user = get_find_user(db, username_decod.token_access_decoding(token).username)
    if user:
        return user
    return False



