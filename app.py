import csv
import io
import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_file, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

from ai.recommender import generate_recommendations

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/customer_platform"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "development-secret")

db = SQLAlchemy(app)
CORS(app)


class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    age = db.Column(db.Integer)
    city = db.Column(db.String(100))
    segment = db.Column(db.String(50), default="New")
    preferred_channel = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    interactions = db.relationship(
        "Interaction",
        backref="customer",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Interaction(db.Model):
    __tablename__ = "interactions"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False
    )
    interaction_type = db.Column(db.String(50), nullable=False)
    channel = db.Column(db.String(30))
    product = db.Column(db.String(120))
    amount = db.Column(db.Numeric(12, 2), default=0)
    sentiment = db.Column(db.String(30))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def customer_dict(c):
    return {
        "id": c.id,
        "name": c.name,
        "email": c.email,
        "age": c.age,
        "city": c.city,
        "segment": c.segment,
        "preferred_channel": c.preferred_channel,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


def interaction_dict(i):
    return {
        "id": i.id,
        "customer_id": i.customer_id,
        "interaction_type": i.interaction_type,
        "channel": i.channel,
        "product": i.product,
        "amount": float(i.amount or 0),
        "sentiment": i.sentiment,
        "notes": i.notes,
        "created_at": i.created_at.isoformat() if i.created_at else None,
    }


def calculate_segment(customer):
    interactions = customer.interactions
    total_spend = sum(float(x.amount or 0) for x in interactions)
    interaction_count = len(interactions)

    if total_spend >= 10000:
        return "High Value"
    if interaction_count >= 8:
        return "Engaged"
    if interaction_count == 0:
        return "New"
    return "Regular"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"})
    except Exception as exc:
        return jsonify({"status": "error", "database": str(exc)}), 500


@app.route("/api/customers", methods=["GET"])
def get_customers():
    search = request.args.get("search", "").strip()
    segment = request.args.get("segment", "").strip()

    query = Customer.query

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Customer.name.ilike(pattern),
                Customer.email.ilike(pattern),
                Customer.city.ilike(pattern)
            )
        )

    if segment:
        query = query.filter_by(segment=segment)

    return jsonify([customer_dict(c) for c in query.order_by(Customer.id.desc()).all()])


@app.route("/api/customers", methods=["POST"])
def create_customer():
    data = request.get_json() or {}

    required = ["name", "email"]
    missing = [x for x in required if not data.get(x)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    if Customer.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 409

    customer = Customer(
        name=data["name"],
        email=data["email"],
        age=data.get("age"),
        city=data.get("city"),
        preferred_channel=data.get("preferred_channel", "Email")
    )

    db.session.add(customer)
    db.session.commit()

    return jsonify(customer_dict(customer)), 201


@app.route("/api/customers/<int:customer_id>", methods=["GET"])
def get_customer(customer_id):
    customer = db.get_or_404(Customer, customer_id)
    result = customer_dict(customer)
    result["interactions"] = [interaction_dict(i) for i in customer.interactions]
    return jsonify(result)


@app.route("/api/customers/<int:customer_id>", methods=["PUT"])
def update_customer(customer_id):
    customer = db.get_or_404(Customer, customer_id)
    data = request.get_json() or {}

    for field in ["name", "email", "age", "city", "preferred_channel"]:
        if field in data:
            setattr(customer, field, data[field])

    customer.segment = calculate_segment(customer)
    db.session.commit()

    return jsonify(customer_dict(customer))


@app.route("/api/customers/<int:customer_id>", methods=["DELETE"])
def delete_customer(customer_id):
    customer = db.get_or_404(Customer, customer_id)
    db.session.delete(customer)
    db.session.commit()
    return jsonify({"message": "Customer deleted"})


@app.route("/api/interactions", methods=["GET"])
def get_interactions():
    rows = Interaction.query.order_by(Interaction.created_at.desc()).all()
    return jsonify([interaction_dict(x) for x in rows])


@app.route("/api/interactions", methods=["POST"])
def create_interaction():
    data = request.get_json() or {}

    customer_id = data.get("customer_id")
    if not customer_id:
        return jsonify({"error": "customer_id is required"}), 400

    customer = db.session.get(Customer, customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    interaction = Interaction(
        customer_id=customer_id,
        interaction_type=data.get("interaction_type", "Other"),
        channel=data.get("channel", "Web"),
        product=data.get("product"),
        amount=data.get("amount", 0),
        sentiment=data.get("sentiment", "Neutral"),
        notes=data.get("notes")
    )

    db.session.add(interaction)
    db.session.flush()

    customer.segment = calculate_segment(customer)
    db.session.commit()

    return jsonify(interaction_dict(interaction)), 201


@app.route("/api/analytics/overview")
def overview():
    customer_count = Customer.query.count()
    interaction_count = Interaction.query.count()
    revenue = db.session.query(func.coalesce(func.sum(Interaction.amount), 0)).scalar()
    positive = Interaction.query.filter_by(sentiment="Positive").count()

    sentiment_total = Interaction.query.filter(
        Interaction.sentiment.isnot(None)
    ).count()

    satisfaction_rate = round((positive / sentiment_total) * 100, 2) if sentiment_total else 0

    return jsonify({
        "customers": customer_count,
        "interactions": interaction_count,
        "revenue": float(revenue or 0),
        "positive_sentiment_rate": satisfaction_rate
    })


@app.route("/api/analytics/segments")
def segments():
    rows = db.session.query(
        Customer.segment,
        func.count(Customer.id)
    ).group_by(Customer.segment).all()

    return jsonify([
        {"segment": segment, "count": count}
        for segment, count in rows
    ])


@app.route("/api/customers/<int:customer_id>/recommendations")
def recommendations(customer_id):
    customer = db.get_or_404(Customer, customer_id)
    interactions = [
        {
            "interaction_type": i.interaction_type,
            "product": i.product,
            "amount": float(i.amount or 0),
            "sentiment": i.sentiment
        }
        for i in customer.interactions
    ]

    return jsonify({
        "customer": customer_dict(customer),
        "recommendations": generate_recommendations(customer, interactions)
    })


def csv_response(rows, filename):
    if not rows:
        return jsonify({"message": "No data available"}), 404

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename
    )


@app.route("/api/export/customers.csv")
def export_customers():
    rows = [customer_dict(c) for c in Customer.query.all()]
    return csv_response(rows, "customers.csv")


@app.route("/api/export/interactions.csv")
def export_interactions():
    rows = [interaction_dict(i) for i in Interaction.query.all()]
    return csv_response(rows, "interactions.csv")


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
