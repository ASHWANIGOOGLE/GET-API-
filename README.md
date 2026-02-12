# Makhana Ordering API

A Flask-based backend for your **Makhana** food brand that supports:
- Viewing all SKUs/products
- Placing customer orders
- Tracking order status and timeline
- Recording payments for placed orders

## Tech Stack
- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite (default local database)

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Server runs at `http://127.0.0.1:5000`.

## API Endpoints

### 1) Health check
`GET /health`

### 2) View all SKUs
`GET /skus`

### 3) Place an order
`POST /orders`

Example request body:
```json
{
  "customer_name": "Rahul Singh",
  "customer_phone": "9999999999",
  "shipping_address": "Sector 62, Noida",
  "items": [
    {"sku_id": 1, "quantity": 2},
    {"sku_id": 2, "quantity": 1}
  ]
}
```

### 4) Get order details
`GET /orders/<order_id>`

### 5) Track order timeline
`GET /orders/<order_id>/track`

### 6) Update order status (for operations/admin flow)
`PATCH /orders/<order_id>/status`

Example:
```json
{
  "status": "shipped",
  "note": "Order handed over to courier"
}
```

### 7) Make payment
`POST /orders/<order_id>/payment`

Example:
```json
{
  "amount": 617.00,
  "method": "upi"
}
```

## Seed Data
On first run, the app creates sample Makhana SKUs automatically:
- Classic Roasted Makhana
- Peri Peri Makhana
- Cheese & Herbs Makhana
- Mint Makhana

## Notes
- Payment API currently records successful payments directly (mocked payment processing).
- You can integrate real payment gateways later (Razorpay/Stripe/etc.) by replacing the payment logic in `POST /orders/<id>/payment`.
