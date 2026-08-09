"""Authenticated per-document WebSocket endpoint."""
from jose import JWTError, jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from app.core.config import settings
from app.database.session import SessionLocal
from app.models.document import Document
from app.models.document_version import DocumentVersion
from app.models.user import User
from app.api.documents import access
from app.websocket.manager import manager

router = APIRouter()

@router.websocket("/ws/documents/{document_id}")
async def document_socket(socket: WebSocket, document_id: int):
    token = socket.query_params.get("token")
    try: user_id = int(jwt.decode(token or "", settings.jwt_secret, algorithms=[settings.jwt_algorithm])["sub"])
    except (JWTError, KeyError, ValueError): await socket.close(code=1008); return
    db: Session = SessionLocal()
    try:
        document = db.scalar(select(Document).options(joinedload(Document.collaborators)).where(Document.id == document_id)); user = db.get(User, user_id)
        if not document or not user: await socket.close(code=1008); return
        try: access(document, user)
        except Exception: await socket.close(code=1008); return
        await manager.connect(document_id, user_id, user.name, socket)
        await socket.send_json({"type":"sync_document","content":document.content,"revision":document.revision,"users":manager.users(document_id)})
        await manager.broadcast(document_id,{"type":"user_joined","user":{"id":user.id,"name":user.name},"users":manager.users(document_id)},exclude=user_id)
        while True:
            event = await socket.receive_json(); kind = event.get("type")
            if kind == "document_update":
                access(document,user,write=True)
                if event.get("base_revision") != document.revision:
                    await socket.send_json({"type":"conflict","content":document.content,"revision":document.revision}); continue
                content = event.get("content")
                if not isinstance(content, str) or len(content) > 1_000_000:
                    await socket.send_json({"type": "error", "detail": "Invalid document content"}); continue
                document.content = content; document.revision += 1
                # Each accepted real-time update is durable and recoverable.
                db.add(DocumentVersion(document_id=document.id, version_number=document.revision, content=content, changed_by=user.id))
                db.commit()
                # The sender also receives the authoritative revision so its next
                # debounced edit is based on the server's serialized state.
                await socket.send_json({"type":"document_update","content":document.content,"revision":document.revision,"user_id":user_id})
                await manager.broadcast(document_id,{"type":"document_update","content":document.content,"revision":document.revision,"user_id":user_id},exclude=user_id)
            elif kind in {"cursor_update","typing_start","typing_stop"}:
                await manager.broadcast(document_id,{"type":kind,"user_id":user_id,"data":event.get("data")},exclude=user_id)
    except WebSocketDisconnect: pass
    finally:
        manager.disconnect(document_id,user_id); await manager.broadcast(document_id,{"type":"user_left","user_id":user_id,"users":manager.users(document_id)}); db.close()
