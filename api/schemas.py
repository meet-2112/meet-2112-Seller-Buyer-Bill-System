from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class HealthResponse(BaseModel):
    status: str
    service: str


class BillItemSchema(BaseModel):
    product: str
    quantity: int
    price: float
    total: float


class BillDetailResponse(BaseModel):
    bill_id: str
    seller: str
    buyer: Optional[str] = None
    created_at: str
    subtotal: float
    tax: float
    grand_total: float
    items: List[BillItemSchema]


class BillVerifyResponse(BaseModel):
    valid: bool
    bill_id: Optional[str] = None
    message: str
