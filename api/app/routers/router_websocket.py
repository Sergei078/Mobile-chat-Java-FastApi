import os
import json

from dotenv import load_dotenv
from fastapi import Depends, APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from jwt.exceptions import InvalidTokenError

from api.app.authorization.token_authorization import Authorization
from api.app.database.database_user import get_find_user, chat_participants, set_messages,get_user_id_username,set_message_read
from api.app.database.db_helper import get_session

load_dotenv()

router = APIRouter()

connections: dict[str, list[WebSocket]] = {}
location_chat_user: dict[str, list[int]] = {}

@router.websocket("/ws/personal_chat")
async def websocket_endpoint(websocket: WebSocket, token: str, db: Session = Depends(get_session)):
    if not token:
        await websocket.close(code=1008, reason="Токен отсутствует")
        return

    try:
        username_aut = Authorization(os.getenv("SECRET_KEY"), os.getenv("ALGORITHM"))
        user_decod = username_aut.token_access_decoding(token).username
        user = get_find_user(db, user_decod)
        if not user:
            await websocket.close(code=1008, reason="Пользователя не существует")
            return
    except InvalidTokenError:
        await websocket.close(code=1008, reason="Невалидный токен")
        return

    if user_decod not in connections:
        connections[user_decod] = []

    await websocket.accept()
    connections[user_decod].append(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            data_json = json.loads(data)

            if data_json["type"] == "ping":
                await websocket.send_json({"type": "pong"})

            if data_json["type"] == "open_chat":

                sender = data_json["sender"]
                chat_id = data_json["chat_id"]

                if sender not in location_chat_user:
                    location_chat_user[sender] = []


                if chat_id not in location_chat_user[sender]:
                    location_chat_user[sender].append(chat_id)

                set_message_read(db, data_json["chat_id"], get_user_id_username(db, user_decod))
                participants = chat_participants(db, data_json["chat_id"])

                read_event = {
                    "type": "messages_read",
                    "chat_id": data_json["chat_id"],
                    "sender": data_json["sender"]
                }

                for user in participants:
                    if user != data_json["sender"]:
                        for ws in connections.get(user, []):
                            try:
                                await ws.send_text(json.dumps(read_event))
                            except:
                                pass

                continue

            elif data_json["type"] == "close_chat":
                location_chat_user[data_json["sender"]].remove(data_json["chat_id"])
                continue



            elif data_json["type"] == "message":

                message = {
                    "type": "message",
                    "chat_id": data_json["chat_id"],
                    "sender": data_json["sender"],
                    "send_time": data_json["send_time"],
                    "message": data_json["message"]
                }

                participants = chat_participants(db, data_json["chat_id"])
                sender = data_json["sender"]
                sender_id = get_user_id_username(db, sender)
                set_messages(
                    db,
                    data_json["chat_id"],
                    sender_id,
                    "text",
                    data_json["send_time"],
                    False,
                    data_json["message"]

                )

                for participant_user in participants:
                    if participant_user != sender:
                        user_in_chat = (
                                participant_user in location_chat_user and
                                data_json["chat_id"] in location_chat_user[participant_user]
                        )

                        for ws in connections.get(participant_user, []).copy():
                            try:
                                await ws.send_text(json.dumps(message))
                            except:
                                connections[participant_user].remove(ws)

                        if user_in_chat:
                            set_message_read(
                                db,
                                data_json["chat_id"],
                                get_user_id_username(db, participant_user)
                            )

                            read_event = {
                                "type": "messages_read",
                                "chat_id": data_json["chat_id"],
                                "sender": participant_user

                            }

                            for ws in connections.get(sender, []).copy():
                                try:
                                    await ws.send_text(json.dumps(read_event))
                                except:
                                    connections[sender].remove(ws)

    except WebSocketDisconnect:
        pass

    finally:
        if user_decod in connections:
            if websocket in connections[user_decod]:
                connections[user_decod].remove(websocket)

            if not connections[user_decod]:
                connections.pop(user_decod, None)


