from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import decode_token

oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> User:
    sub = decode_token(token)
    if not sub or not sub.isdigit():
        raise HTTPException(401, "Session invalide ou expirée.")
    user = db.get(User, int(sub))
    if not user:
        raise HTTPException(401, "Utilisateur introuvable.")
    return user
