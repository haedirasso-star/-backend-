from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from datetime import datetime
import os, uuid
from .database import db
from .auth import get_current_user
from .settings import settings

router = APIRouter(prefix="/deposits", tags=["deposits"])

@router.post("")
async def create_deposit(
    amount: int = Form(...),
    bank: str = Form(...),  # "Super Key" or "FIB"
    tx_reference: str = Form(None),
    image: UploadFile = File(None),
    user=Depends(get_current_user)
):
    if bank not in ["Super Key", "FIB"]:
        raise HTTPException(400, "Invalid bank")
    image_url = None
    if image:
        ext = os.path.splitext(image.filename)[1] or ".jpg"
        fname = f"{uuid.uuid4().hex}{ext}"
        path = os.path.join(settings.UPLOAD_DIR, fname)
        with open(path, "wb") as f:
            f.write(await image.read())
        image_url = f"/uploads/{fname}"
    doc = {
        "user_id": str(user["_id"]),
        "amount": int(amount),
        "bank": bank,
        "tx_reference": tx_reference,
        "image_url": image_url,
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    res = await db.deposits.insert_one(doc)
    return {"ok": True, "deposit_id": str(res.inserted_id)}

@router.get("")
async def my_deposits(user=Depends(get_current_user)):
    cur = db.deposits.find({"user_id": str(user["_id"])}).sort("created_at", -1)
    out = []
    async for d in cur:
        d["id"] = str(d["_id"])
        out.append(d)
    return out