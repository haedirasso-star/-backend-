from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal, List, Dict, Any
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    phone: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: str
    email: EmailStr
    phone: str
    name: str
    is_admin: bool
    points: int

class DepositCreate(BaseModel):
    amount: int
    bank: Literal["Super Key", "FIB"]
    tx_reference: Optional[str] = None

class DepositOut(BaseModel):
    id: str
    user_id: str
    amount: int
    bank: str
    image_url: Optional[str] = None
    status: Literal["pending","approved","rejected"]
    created_at: datetime

class Service(BaseModel):
    id: str
    slug: str
    platform: str
    name: str
    unit: str
    price_per_unit_points: int
    min_qty: int = 1
    max_qty: int = 1000000
    fields: List[str]  # e.g., ["username"] or ["link"]

class ServiceUpsert(BaseModel):
    slug: str
    platform: str
    name: str
    unit: str
    price_per_unit_points: int
    min_qty: int = 1
    max_qty: int = 1000000
    fields: List[str]

class OrderCreate(BaseModel):
    service_slug: str
    quantity: int
    payload: Dict[str, Any]  # {username:..., link:...}

class OrderOut(BaseModel):
    id: str
    user_id: str
    service_slug: str
    quantity: int
    cost_points: int
    payload: Dict[str, Any]
    status: Literal["pending","processing","completed","failed"]
    created_at: datetime