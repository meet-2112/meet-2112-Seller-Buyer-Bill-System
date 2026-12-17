import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# Initialize Django ORM before importing models
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "seller_buyer_bill.settings")
import django
django.setup()

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from api.schemas import HealthResponse, BillDetailResponse, BillVerifyResponse, BillItemSchema
from bills.models import Bill

app = FastAPI(
    title="Seller Buyer Bill API",
    description="FastAPI service for digital bill query & verification connected to the shared SQLite database.",
    version="1.0.0"
)

# Enable CORS for cross-origin integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def get_health():
    return {
        "status": "ok",
        "service": "seller_buyer_bill_api"
    }


@app.get("/api/bills/{bill_id}", response_model=BillDetailResponse)
def get_bill_detail(bill_id: str):
    try:
        bill = Bill.objects.select_related('seller', 'buyer').prefetch_related('items').get(bill_id=bill_id)
    except Bill.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"valid": False, "message": "Bill not found"}
        )

    seller_name = bill.seller.get_full_name() or bill.seller.username
    buyer_name = (bill.buyer.get_full_name() or bill.buyer.username) if bill.buyer else None

    items_data = [
        BillItemSchema(
            product=item.product_name,
            quantity=item.quantity,
            price=float(item.price),
            total=float(item.total)
        )
        for item in bill.items.all()
    ]

    return BillDetailResponse(
        bill_id=bill.bill_id,
        seller=seller_name,
        buyer=buyer_name,
        created_at=bill.created_at.isoformat(),
        subtotal=float(bill.subtotal),
        tax=float(bill.tax),
        grand_total=float(bill.grand_total),
        items=items_data
    )


@app.get("/api/bills/{bill_id}/verify", response_model=BillVerifyResponse)
def verify_bill(bill_id: str):
    try:
        bill = Bill.objects.get(bill_id=bill_id)
        return BillVerifyResponse(
            valid=True,
            bill_id=bill.bill_id,
            message="Bill is valid"
        )
    except Bill.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"valid": False, "message": "Bill not found"}
        )
