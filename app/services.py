from fastapi import APIRouter, HTTPException, Depends
from .database import db
from .models import Service, ServiceUpsert
from .auth import get_current_user

router = APIRouter(prefix="/services", tags=["services"])

@router.get("")
async def list_services():
    cur = db.services.find({})
    out = []
    async for s in cur:
        s["id"] = str(s["_id"])
        out.append(s)
    return out

@router.post("", dependencies=[Depends(get_current_user)])
async def upsert_service(payload: ServiceUpsert, user=Depends(get_current_user)):
    if user["email"] != "haedir92h@gmail.com":
        raise HTTPException(403, "Admin only")
    await db.services.update_one({"slug": payload.slug}, {"$set": payload.model_dump()}, upsert=True)
    return {"ok": True}