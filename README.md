# Makhana Ordering API + Web App

This project now includes:
- A Flask backend API for SKUs, orders, tracking, and payments
- A simple browser-based dashboard to use the app visually

## Where you will see the application
After running the server, open:
- **http://127.0.0.1:5000/** → full web application UI
- **http://127.0.0.1:5000/skus** → raw SKU API response

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Main features
- View all Makhana SKUs
- Place a new order
- Check order details
- Track order timeline
- Make payment for an order

## API Endpoints
- `GET /` Web UI
- `GET /health`
- `GET /skus`
- `POST /orders`
- `GET /orders/<order_id>`
- `GET /orders/<order_id>/track`
- `PATCH /orders/<order_id>/status`
- `POST /orders/<order_id>/payment`

## Example order body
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
