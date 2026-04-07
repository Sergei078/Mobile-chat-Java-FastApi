from pydantic import BaseModel

class Token(BaseModel):
    access_token: str

class TokenData(BaseModel):
    username: str | None = None

class User(BaseModel):
    username: str

class RegisterRequest(BaseModel):
    username: str
    first_name: str
    password: str

class ChatsUsers(BaseModel):
    chats: str
    id_chat: int

class CreateChats(BaseModel):
    recipient_username: str

class Messages(BaseModel):
    sender: str
    chat_id: int
    type_message: str = 'text'
    send_time: str
    message_read: bool = False
    message: str

class ChatsResponse(BaseModel):
    first_name: str
    chat_id: int
    last_message: str | None
    time_sender: str | None

    class Config:
        from_attributes = True

class ChatsSearchResponse(BaseModel):
    first_name: str
    chat_id: int
    username: str

    class Config:
        from_attributes = True