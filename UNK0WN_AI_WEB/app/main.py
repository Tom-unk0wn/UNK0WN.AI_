from datetime import datetime, timezone
from pathlib import Path
import secrets, base64

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import User, Conversation, Message, Memory
from app.schemas import RegisterIn, LoginIn, ChatIn, MemoryIn, ImageIn, AutomationIn, CodeIn, RunCodeIn
from app.security import hash_password, verify_password, create_access_token
from app.deps import current_user
from app.ai import answer, image_generate, vision
from app.tools import code_review, automation_plan, run_python_in_docker

Base.metadata.create_all(bind=engine)
app = FastAPI(title="UNK0WN.AI", version="3.0.0", description="Personal AI workspace")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()],
                   allow_credentials=True, allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])
STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")

@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")

@app.get("/api/health")
def health():
    return {"status": "online", "version": "3.0.0", "ai_ready": bool(settings.openai_api_key and settings.openai_chat_model)}

@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if not settings.allow_registration:
        raise HTTPException(403, "Les inscriptions sont fermées.")
    email = str(data.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Cette adresse e-mail est déjà utilisée.")
    is_admin = bool(settings.admin_email and email == settings.admin_email.lower())
    user = User(email=email, password_hash=hash_password(data.password), is_admin=is_admin)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer", "email": user.email}

@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Identifiants incorrects.")
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer", "email": user.email}

@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "email": user.email, "is_admin": user.is_admin}

@app.get("/api/conversations")
def list_conversations(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.scalars(select(Conversation).where(Conversation.owner_id == user.id).order_by(Conversation.updated_at.desc()).limit(100)).all()
    return [{"id": c.id, "title": c.title, "updated_at": c.updated_at.isoformat()} for c in rows]

def owned_conversation(cid: int, db: Session, user: User):
    c = db.scalar(select(Conversation).where(Conversation.id == cid, Conversation.owner_id == user.id))
    if not c: raise HTTPException(404, "Conversation introuvable.")
    return c

@app.get("/api/conversations/{cid}")
def get_conversation(cid: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    c = owned_conversation(cid, db, user)
    return {"id": c.id, "title": c.title, "messages": [{"role": m.role, "content": m.content} for m in c.messages]}

@app.delete("/api/conversations/{cid}")
def remove_conversation(cid: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    c = owned_conversation(cid, db, user); db.delete(c); db.commit()
    return {"deleted": True}

@app.post("/api/chat")
def chat(data: ChatIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    c = owned_conversation(data.conversation_id, db, user) if data.conversation_id else None
    if not c:
        c = Conversation(owner_id=user.id, title=data.message[:70])
        db.add(c); db.commit(); db.refresh(c)
    db.add(Message(conversation_id=c.id, role="user", content=data.message)); db.commit()
    history = db.scalars(select(Message).where(Message.conversation_id == c.id).order_by(Message.id.desc()).limit(40)).all()
    memories = db.scalars(select(Memory.content).where(Memory.user_id == user.id).order_by(Memory.id.desc()).limit(20)).all()
    try:
        reply = answer([{"role": m.role, "content": m.content} for m in reversed(history)], list(reversed(memories)))
    except HTTPException: raise
    except Exception as exc: raise HTTPException(502, "Le service IA n'a pas répondu.") from exc
    db.add(Message(conversation_id=c.id, role="assistant", content=reply))
    c.updated_at = datetime.now(timezone.utc); db.commit()
    return {"conversation_id": c.id, "reply": reply}

@app.get("/api/memories")
def memories(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.scalars(select(Memory).where(Memory.user_id == user.id).order_by(Memory.id.desc())).all()
    return [{"id": m.id, "content": m.content} for m in rows]

@app.post("/api/memories")
def add_memory(data: MemoryIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    m = Memory(user_id=user.id, content=data.content); db.add(m); db.commit(); db.refresh(m)
    return {"id": m.id, "content": m.content}

@app.delete("/api/memories/{mid}")
def delete_memory(mid: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    m = db.scalar(select(Memory).where(Memory.id == mid, Memory.user_id == user.id))
    if not m: raise HTTPException(404, "Mémoire introuvable.")
    db.delete(m); db.commit(); return {"deleted": True}

@app.post("/api/images")
def create_image(data: ImageIn, user: User = Depends(current_user)):
    try:
        raw = image_generate(data.prompt)
        name = secrets.token_urlsafe(20) + ".png"
        (settings.upload_dir / name).write_bytes(raw)
        return {"url": f"/api/files/{name}"}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(502, "La génération d'image a échoué.") from exc

@app.post("/api/vision")
async def analyze(file: UploadFile = File(...), question: str = Query("Décris cette image."), user: User = Depends(current_user)):
    allowed = {"image/png", "image/jpeg", "image/webp"}
    if file.content_type not in allowed: raise HTTPException(415, "Formats acceptés : PNG, JPEG, WEBP.")
    raw = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(raw) > settings.max_upload_mb * 1024 * 1024: raise HTTPException(413, "Image trop volumineuse.")
    try: return {"analysis": vision(question[:2500], file.content_type, raw)}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(502, "L'analyse de l'image a échoué.") from exc

@app.get("/api/files/{name}")
def file(name: str, user: User = Depends(current_user)):
    if not name.endswith(".png") or "/" in name or "\\\\" in name: raise HTTPException(404, "Fichier introuvable.")
    path = (settings.upload_dir / name).resolve()
    if path.parent != settings.upload_dir.resolve() or not path.is_file(): raise HTTPException(404, "Fichier introuvable.")
    return FileResponse(path, media_type="image/png")

@app.post("/api/automation/plan")
def plan(data: AutomationIn, user: User = Depends(current_user)):
    try: return {"plan": automation_plan(data.task), "execution_enabled": False, "approval_required": True}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(502, "Impossible de préparer ce plan.") from exc

@app.post("/api/code/review")
def review(data: CodeIn, user: User = Depends(current_user)):
    return {"review": code_review(data.code, data.language)}

@app.post("/api/code/run")
def run_code(data: RunCodeIn, user: User = Depends(current_user)):
    try: return run_python_in_docker(data.code)
    except RuntimeError as exc: raise HTTPException(503, str(exc)) from exc

@app.get("/api/admin/overview")
def admin(db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not user.is_admin: raise HTTPException(403, "Accès administrateur requis.")
    return {"users": db.scalar(select(func.count()).select_from(User)),
            "conversations": db.scalar(select(func.count()).select_from(Conversation)),
            "memories": db.scalar(select(func.count()).select_from(Memory))}
