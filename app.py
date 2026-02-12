from datetime import datetime
from decimal import Decimal

from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///makhana.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class SKU(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    shipping_address = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(40), nullable=False, default="created")
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    payment_status = db.Column(db.String(40), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    sku_id = db.Column(db.Integer, db.ForeignKey("sku.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)

    order = db.relationship("Order", backref=db.backref("items", lazy=True, cascade="all, delete-orphan"))
    sku = db.relationship("SKU")


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(40), nullable=False)
    status = db.Column(db.String(40), nullable=False, default="success")
    paid_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class TrackingEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    status = db.Column(db.String(80), nullable=False)
    note = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)



def seed_skus():
    if SKU.query.count() > 0:
        return

    seed_data = [
        ("Classic Roasted Makhana", "Lightly salted roasted lotus seeds", Decimal("199.00"), 120),
        ("Peri Peri Makhana", "Spicy peri-peri flavored makhana", Decimal("219.00"), 80),
        ("Cheese & Herbs Makhana", "Creamy cheese and herb seasoning", Decimal("229.00"), 60),
        ("Mint Makhana", "Cool mint flavored crunch", Decimal("209.00"), 75),
    ]
    for name, description, price, stock in seed_data:
        db.session.add(SKU(name=name, description=description, price=price, stock=stock))
    db.session.commit()




@app.route("/", methods=["GET"])
def home_page():
    return render_template("index.html")

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "service": "makhana-ordering-api"})


@app.route("/skus", methods=["GET"])
def list_skus():
    skus = SKU.query.order_by(SKU.id.asc()).all()
    return jsonify(
        [
            {
                "id": sku.id,
                "name": sku.name,
                "description": sku.description,
                "price": float(sku.price),
                "stock": sku.stock,
            }
            for sku in skus
        ]
    )


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    required = ["customer_name", "customer_phone", "shipping_address", "items"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    items = data["items"]
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "items must be a non-empty list"}), 400

    order = Order(
        customer_name=data["customer_name"],
        customer_phone=data["customer_phone"],
        shipping_address=data["shipping_address"],
    )
    db.session.add(order)

    order_total = Decimal("0.00")
    for item in items:
        sku_id = item.get("sku_id")
        quantity = int(item.get("quantity", 0))

        sku = SKU.query.get(sku_id)
        if not sku:
            db.session.rollback()
            return jsonify({"error": f"SKU {sku_id} not found"}), 404
        if quantity <= 0:
            db.session.rollback()
            return jsonify({"error": "quantity must be greater than 0"}), 400
        if sku.stock < quantity:
            db.session.rollback()
            return jsonify({"error": f"Insufficient stock for SKU {sku_id}"}), 400

        sku.stock -= quantity
        line_total = Decimal(sku.price) * quantity
        order_total += line_total
        db.session.add(
            OrderItem(order=order, sku=sku, quantity=quantity, unit_price=sku.price)
        )

    order.total_amount = order_total
    db.session.flush()

    db.session.add(
        TrackingEvent(
            order_id=order.id,
            status="created",
            note="Order placed successfully",
        )
    )
    db.session.commit()

    return jsonify({"order_id": order.id, "status": order.status, "total_amount": float(order.total_amount)}), 201


@app.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id: int):
    order = Order.query.get_or_404(order_id)
    return jsonify(
        {
            "id": order.id,
            "customer_name": order.customer_name,
            "customer_phone": order.customer_phone,
            "shipping_address": order.shipping_address,
            "status": order.status,
            "payment_status": order.payment_status,
            "total_amount": float(order.total_amount),
            "created_at": order.created_at.isoformat(),
            "items": [
                {
                    "sku_id": item.sku_id,
                    "sku_name": item.sku.name,
                    "quantity": item.quantity,
                    "unit_price": float(item.unit_price),
                    "line_total": float(Decimal(item.unit_price) * item.quantity),
                }
                for item in order.items
            ],
        }
    )


@app.route("/orders/<int:order_id>/track", methods=["GET"])
def track_order(order_id: int):
    Order.query.get_or_404(order_id)
    events = TrackingEvent.query.filter_by(order_id=order_id).order_by(TrackingEvent.created_at.asc()).all()
    return jsonify(
        [
            {
                "status": event.status,
                "note": event.note,
                "created_at": event.created_at.isoformat(),
            }
            for event in events
        ]
    )


@app.route("/orders/<int:order_id>/status", methods=["PATCH"])
def update_order_status(order_id: int):
    order = Order.query.get_or_404(order_id)
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    note = data.get("note", "Status updated")

    if not new_status:
        return jsonify({"error": "status is required"}), 400

    order.status = new_status
    db.session.add(TrackingEvent(order_id=order.id, status=new_status, note=note))
    db.session.commit()

    return jsonify({"message": "Order status updated", "order_id": order.id, "status": order.status})


@app.route("/orders/<int:order_id>/payment", methods=["POST"])
def make_payment(order_id: int):
    order = Order.query.get_or_404(order_id)
    data = request.get_json(silent=True) or {}

    amount = data.get("amount")
    method = data.get("method")

    if amount is None or method is None:
        return jsonify({"error": "amount and method are required"}), 400

    amount = Decimal(str(amount))
    if amount <= 0:
        return jsonify({"error": "amount must be greater than 0"}), 400

    if amount != Decimal(order.total_amount):
        return jsonify({"error": "amount must exactly match order total"}), 400

    payment = Payment(order_id=order.id, amount=amount, method=method, status="success")
    order.payment_status = "paid"
    db.session.add(payment)
    db.session.add(
        TrackingEvent(order_id=order.id, status="payment_received", note=f"Payment received via {method}")
    )
    db.session.commit()

    return jsonify({"message": "Payment successful", "order_id": order.id, "payment_status": order.payment_status})


with app.app_context():
    db.create_all()
    seed_skus()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
