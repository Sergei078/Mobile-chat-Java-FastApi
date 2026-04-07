

from fastapi import FastAPI

from api.app.routers.router_authorization import router as users_auth_router
from api.app.routers.router_websocket import router as users_websocket_router
from api.app.routers.router_chats import router as users_chat_router
from api.app.routers.router_messages import router as users_message_router

app = FastAPI(title="API для мобильного онлайн чата", version="1.0.0")

prefix_path: str = "/api/mobile_chat"

app.include_router(users_auth_router, prefix=prefix_path)
app.include_router(users_websocket_router, prefix=prefix_path)
app.include_router(users_chat_router, prefix=prefix_path)
app.include_router(users_message_router, prefix=prefix_path)
