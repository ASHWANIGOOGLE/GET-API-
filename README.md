# Makhana Ordering API + Web App

This project includes:
- Flask backend APIs for SKUs, orders, tracking, and payments
- Browser dashboard UI

## If `http://127.0.0.1:5000/` is not working
Most common reasons are:
1. App server is not started
2. Dependencies are not installed
3. App is running on a different host/port

Use this exact flow:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

When server starts, open any one:
- `http://127.0.0.1:5000/`
- `http://localhost:5000/`

The app now binds to `0.0.0.0:5000`, so it also works from mapped/container ports.

## Health check
If UI does not load, test API directly:

```bash
curl http://127.0.0.1:5000/health
```

Expected response:
```json
{"status":"ok","service":"makhana-ordering-api"}
```

## API Endpoints
- `GET /` Web UI
- `GET /health`
- `GET /skus`
- `POST /orders`
- `GET /orders/<order_id>`
- `GET /orders/<order_id>/track`
- `PATCH /orders/<order_id>/status`
- `POST /orders/<order_id>/payment`
