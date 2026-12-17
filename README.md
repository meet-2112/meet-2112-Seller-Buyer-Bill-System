# Seller Buyer Bill System (Django + FastAPI + QR Code)

A complete production-style digital billing, invoicing, and verification platform powered by **Django**, **FastAPI**, **QR Code Generation**, and a unified **SQLite** database.

---

## Features

- **Role-Based Authentication**: Distinct roles and workflows for **Sellers** and **Buyers**.
- **Dynamic Invoice Builder**: Real-time JavaScript calculations for line items, quantities, unit prices, subtotal, tax, and grand total with server-side validation.
- **Automated QR Code Generation**: Every bill automatically generates a high-resolution QR code embedding a secure verification link (`/bill/<bill_id>/scan/`).
- **Public & Buyer Verification**: Scan QR code directly via smartphone or enter Bill ID on the web portal to verify authenticity.
- **Buyer Bill Vault**: Buyers can save verified scanned bills directly into their personal account for lifelong access.
- **FastAPI Microservice**: High-performance REST API running on port `8001` querying the same SQLite database via Django ORM.
- **Modern Dark Dashboard**: Custom responsive UI styled with CSS tokens, glassmorphism, and interactive micro-animations.

---

## Project Structure

```text
seller_buyer_bill/
│
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
│
├── seller_buyer_bill/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── bills/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   ├── migrations/
│   │   └── 0001_initial.py
│   └── templates/
│       └── bills/
│           ├── base.html
│           ├── home.html
│           ├── login.html
│           ├── register.html
│           ├── dashboard.html
│           ├── products.html
│           ├── product_form.html
│           ├── product_confirm_delete.html
│           ├── create_bill.html
│           ├── bill_detail.html
│           ├── my_bills.html
│           ├── buyer_dashboard.html
│           ├── buyer_my_bills.html
│           ├── scan_bill.html
│           └── verify_bill.html
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
└── media/
    └── qr_codes/
```

---

## Installation & Setup

### 1. Virtual Environment

Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

---

## Running the Servers

### 1. Start Django Web Application (Port 8000)

```bash
python manage.py runserver 8000
```
- Web Application: **http://127.0.0.1:8000**
- Django Admin: **http://127.0.0.1:8000/admin/**

### 2. Start FastAPI Service (Port 8001)

In a second terminal window:

```bash
uvicorn api.main:app --reload --port 8001
```
- API Health: **http://127.0.0.1:8001/api/health**
- Interactive Swagger Docs: **http://127.0.0.1:8001/docs**

---

## Application URLs

| Route | Purpose |
| :--- | :--- |
| `/` | Landing / Home Page |
| `/register/seller/` | Seller Registration |
| `/register/buyer/` | Buyer Registration |
| `/login/` | Role-aware Login |
| `/logout/` | User Logout |
| `/seller/dashboard/` | Seller Overview & Analytics |
| `/seller/products/` | Product Inventory & Catalog |
| `/seller/products/create/` | Add New Product |
| `/seller/products/<id>/edit/` | Edit Product |
| `/seller/products/<id>/delete/` | Delete Product |
| `/seller/bills/create/` | Dynamic Invoice & QR Builder |
| `/seller/bills/` | Seller's Invoices List |
| `/seller/bills/<bill_id>/` | Seller Invoice Detail & QR Download |
| `/bill/<bill_id>/scan/` | Public QR Scan & Verification Page |
| `/bill/<bill_id>/save/` | Save Scanned Bill to Buyer Vault |
| `/verify/` | Search & Verify Bill by ID |
| `/buyer/dashboard/` | Buyer Spending & Vault Dashboard |
| `/buyer/my-bills/` | Buyer Saved Invoices List |
| `/buyer/bills/<bill_id>/` | Saved Bill Receipt View |
| `/admin/` | Django Administration Portal |

---

## FastAPI Endpoints

Both Django and FastAPI communicate directly with the same `db.sqlite3` file.

### 1. Health Check
`GET http://127.0.0.1:8001/api/health`
```json
{
  "status": "ok",
  "service": "seller_buyer_bill_api"
}
```

### 2. Get Bill Details
`GET http://127.0.0.1:8001/api/bills/BILL-2026-XXXXXX`
```json
{
  "bill_id": "BILL-2026-185236",
  "seller": "John Hardware",
  "buyer": null,
  "created_at": "2026-09-22T14:59:35.951921+00:00",
  "subtotal": 630.0,
  "tax": 0.0,
  "grand_total": 630.0,
  "items": [
    {
      "product": "Pipe 1/2\"",
      "quantity": 2,
      "price": 120.0,
      "total": 240.0
    },
    {
      "product": "Valve",
      "quantity": 3,
      "price": 80.0,
      "total": 240.0
    },
    {
      "product": "Connector",
      "quantity": 5,
      "price": 30.0,
      "total": 150.0
    }
  ]
}
```

### 3. Verify Bill
`GET http://127.0.0.1:8001/api/bills/BILL-2026-XXXXXX/verify`
```json
{
  "valid": true,
  "bill_id": "BILL-2026-185236",
  "message": "Bill is valid"
}
```
*If not found, returns HTTP `404 Not Found` with `{"valid": false, "message": "Bill not found"}`.*

---

## User Workflows

### 🏪 Seller Workflow
1. Register at `/register/seller/` or login at `/login/`.
2. Navigate to **Products** (`/seller/products/`) &rarr; Add items (e.g. *Pipe 1/2"*, *Valve*, *Connector*).
3. Click **+ Create Bill** (`/seller/bills/create/`).
4. Select products from dropdown; prices auto-populate. Adjust quantities or add custom items.
5. Click **⚡ Generate Bill & QR Code**.
6. View invoice, download QR code image, or copy the verification link to share with customer.

### 🛒 Buyer Workflow
1. Buyer scans the QR code printed on the physical/digital receipt using a smartphone camera.
2. The URL opens `/bill/BILL-2026-XXXXXX/scan/` showing merchant info, item breakdown, and verified status.
3. If logged in as a buyer, click **💾 Save Bill to My Account**.
4. Access all saved receipts anytime in **Saved Bills** (`/buyer/my-bills/`).

---

## Database & ORM Integration

- **Single Shared Database**: `db.sqlite3` in project root.
- **Django ORM in FastAPI**: FastAPI initializes `django.setup()` upon application launch, allowing high-speed direct queries against Django models without redundant database engines or connection pooling conflicts.

---

## Troubleshooting

- **DisallowedHost Error**: Ensure `ALLOWED_HOSTS = ['*']` in `seller_buyer_bill/settings.py` for local testing.
- **QR Code Image 404**: In development mode, `seller_buyer_bill/urls.py` automatically serves `media/` via `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)`.
- **FastAPI Model Import Error**: Ensure you launch Uvicorn from the project root directory (`m:\django\QRCODE`) using `uvicorn api.main:app --reload --port 8001`.
