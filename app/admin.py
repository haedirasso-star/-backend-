from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from .database import db
from .auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/admin", tags=["admin"])

def assert_admin(user):
    from .settings import settings
    if user["email"] != settings.ADMIN_EMAIL:
        raise HTTPException(403, "Admin only")

@router.get("/stats")
async def stats(user=Depends(get_current_user)):
    assert_admin(user)
    users = await db.users.count_documents({})
    orders = await db.orders.count_documents({})
    deposits = await db.deposits.count_documents({})
    pending_deposits = await db.deposits.count_documents({"status": "pending"})
    return {"users": users, "orders": orders, "deposits": deposits, "pending_deposits": pending_deposits}

@router.post("/deposits/{deposit_id}/approve")
async def approve_deposit(deposit_id: str, user=Depends(get_current_user)):
    assert_admin(user)
    dep = await db.deposits.find_one({"_id": ObjectId(deposit_id)})
    if not dep:
        raise HTTPException(404, "Deposit not found")
    if dep["status"] != "pending":
        raise HTTPException(400, "Already processed")
    await db.deposits.update_one({"_id": dep["_id"]}, {"$set": {"status": "approved"}})
    # credit points
    await db.users.update_one({"_id": ObjectId(dep["user_id"])}, {"$inc": {"points": int(dep["amount"])}})
    return {"ok": True}

@router.post("/deposits/{deposit_id}/reject")
async def reject_deposit(deposit_id: str, user=Depends(get_current_user)):
    assert_admin(user)
    dep = await db.deposits.find_one({"_id": ObjectId(deposit_id)})
    if not dep:
        raise HTTPException(404, "Deposit not found")
    if dep["status"] != "pending":
        raise HTTPException(400, "Already processed")
    await db.deposits.update_one({"_id": dep["_id"]}, {"$set": {"status": "rejected"}})
    return {"ok": True}

@router.post("/orders/{order_id}/status")
async def set_order_status(order_id: str, status: str, user=Depends(get_current_user)):
    assert_admin(user)
    if status not in ["pending","processing","completed","failed"]:
        raise HTTPException(400, "Invalid status")
    from bson import ObjectId
    await db.orders.update_one({"_id": ObjectId(order_id)}, {"$set": {"status": status}})
    return {"ok": True}

@router.post("/users/{user_id}/points")
async def set_user_points(user_id: str, delta: int, user=Depends(get_current_user)):
    assert_admin(user)
    from bson import ObjectId
    await db.users.update_one({"_id": ObjectId(user_id)}, {"$inc": {"points": delta}})
    return {"ok": True}