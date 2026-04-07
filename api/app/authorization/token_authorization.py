from datetime import datetime, timedelta, timezone
import jwt

from api.app.schemes.schemes import TokenData
from jwt.exceptions import InvalidTokenError

class Authorization:

    def __init__(self, secret_key: str, algorithm: str, default_lifetime: int = 15):
        self.__secret_key = secret_key
        self.__algorithm = algorithm
        self.__default_lifetime = default_lifetime

    def create_access_token(self, data: dict, expires_delta: timedelta | None = None) -> str:
        """
            Генерирует новый токен для пользователя

            Returns:
                encoded_jwt: access_token
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=self.__default_lifetime)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.__secret_key, self.__algorithm)
        return encoded_jwt

    def token_access_decoding(self, token: str) -> TokenData | None:
        """
            Декодирует токен и получает из него username

            Args:
            token (str): токен

            Returns:
                username: имя пользователя
                None: ошибка декодирования токена
        """
        try:
            payload = jwt.decode(token, self.__secret_key, self.__algorithm)
            username = payload.get("sub")
            if username is None:
                return None
            return TokenData(username=username)
        except InvalidTokenError:
            return None


