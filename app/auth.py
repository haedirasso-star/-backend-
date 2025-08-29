from fastapi import APIRouter, HTTPException, Depends
from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt
from pydantic import EmailStr
from .database import db
from .settings import settings
from .models import UserCreate, UserLogin, UserOut
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["auth"])
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer = HTTPBearer()

async def find_user_by_email(email: str):
    return await db.users.find_one({"email": email})

def encode_jwt(payload: dict, minutes: int = None):
    if minutes is None:
        minutes = settings.JWT_EXPIRES_MIN
    to_encode = payload.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(minutes=minutes)
    token = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
    return token

def decode_jwt(token: str):
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except Exception:
        return None

async def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer)):
    data = decode_jwt(token.credentials)
    if not data:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = await db.users.find_one({"_id": data.get("uid")})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    user["id"] = str(user["_id"])
    user["is_admin"] = (user["email"] == settings.ADMIN_EMAIL)
    return user

@router.post("/register")
async def register(payload: UserCreate):
    if await find_user_by_email(payload.email):
        raise HTTPException(400, "Email already registered")
    hashed = pwd.hash(payload.password)
    doc = {
        "email": payload.email,
        "password": hashed,
        "phone": payload.phone,
        "name": payload.name,
        "points": 0,
        "created_at": datetime.utcnow(),
    }
    res = await db.users.insert_one(doc)
    return {"ok": True}

@router.post("/login")
async def login(payload: UserLogin):
    user = await find_user_by_email(payload.email)
    if not user or not pwd.verify(payload.password, user["password"]):
        raise HTTPException(401, "Invalid credentials")
    token = encode_jwt({"uid": str(user["_id"]), "email": user["email"]})
    return {"token": token, "is_admin": user["email"] == settings.ADMIN_EMAIL}

@router.get("/me")
async def me(user=Depends(get_current_user)):
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "phone": user["phone"],
        "name": user["name"],
        "points": user.get("points",0),
        "is_admin": user["email"] == settings.ADMIN_EMAIL
    }