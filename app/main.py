from flask import Flask, jsonify, request

from app.db import get_connection
from app.fees import calculate_fee
from app.validation import ValidationError, parse_transfer_request


def transfer_to_dict(row):
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": str(row["amount"]),
        "fee": str(row["fee"]),
        "total": str(row["total"]),
        "status": row["status"],
        "createdAt": row["created_at"].isoformat(),
    }


def create_app():
    app = Flask(__name__)

    @app.get("/health")
    def health():
        try:
            with get_connection() as conn:
                conn.execute("SELECT 1")
        except Exception:
            return jsonify({"status": "error", "detail": "database unreachable"}), 503
        return jsonify({"status": "ok"})

    @app.post("/transfers")
    def create_transfer():
        data = request.get_json(silent=True)
        try:
            customer_id, recipient_id, amount = parse_transfer_request(data)
        except ValidationError as e:
            return jsonify({"error": str(e)}), 400

        fee = calculate_fee(amount)
        total = amount + fee

        with get_connection() as conn:
            customer = conn.execute(
                "SELECT id FROM customers WHERE id = %s", (customer_id,)
            ).fetchone()
            if customer is None:
                return jsonify({"error": "customer does not exist"}), 400

            recipient = conn.execute(
                "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
                (recipient_id, customer_id),
            ).fetchone()
            if recipient is None:
                return jsonify(
                    {"error": "recipient does not exist or does not belong to this customer"}
                ), 400

            row = conn.execute(
                """
                INSERT INTO transfers
                    (customer_id, recipient_id, amount, fee, total, status)
                VALUES (%s, %s, %s, %s, %s, 'PENDING')
                RETURNING *
                """,
                (customer_id, recipient_id, amount, fee, total),
            ).fetchone()

        return jsonify(transfer_to_dict(row)), 201

    return app