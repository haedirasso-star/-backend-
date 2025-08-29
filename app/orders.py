from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from .database import db
from .models import OrderCreate
from .auth import get_current_user

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("")
async def create_order(payload: OrderCreate, user=Depends(get_current_user)):
    service = await db.services.find_one({"slug": payload.service_slug})
    if not service:
        raise HTTPException(404, "Service not found")
    qty = max(service.get("min_qty",1), min(payload.quantity, service.get("max_qty", 1000000)))
    cost = qty * int(service.get("price_per_unit_points", 0))
    # Ensure sufficient points
    u = await db.users.find_one({"_id": user["_id"]})
    if u.get("points",0) < cost:
        raise HTTPException(400, "Insufficient points")
    # Deduct points
    await db.users.update_one({"_id": user["_id"]}, {"$inc": {"points": -cost}})
    doc = {
        "user_id": str(user["_id"]),
        "service_slug": payload.service_slug,
        "quantity": qty,
        "cost_points": cost,
        "payload": payload.payload,
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    res = await db.orders.insert_one(doc)
    return {"ok": True, "order_id": str(res.inserted_id), "sla": "Your request will be completed within 1–30 minutes. Please wait."}

@router.get("")
async def my_orders(user=Depends(get_current_user)):
    cur = db.orders.find({"user_id": str(user["_id"])}).sort("created_at", -1)
    out = []
    async for o in cur:
        o["id"] = str(o["_id"])
        out.append(o)
    return out