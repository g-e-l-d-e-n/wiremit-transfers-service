from flask import Flask, jsonify, request

from app.db import get_connection
from app.fees import calculate_fee
from app.validation import ValidationError, parse_transfer_request

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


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

    @app.get("/transfers/<int:transfer_id>")
    def get_transfer(transfer_id):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM transfers WHERE id = %s", (transfer_id,)
            ).fetchone()
        if row is None:
            return jsonify({"error": "transfer not found"}), 404
        return jsonify(transfer_to_dict(row))

    @app.patch("/transfers/<int:transfer_id>/cancel")
    def cancel_transfer(transfer_id):
        with get_connection() as conn:
            # One atomic statement: only a PENDING transfer can be cancelled,
            # so two requests at once cannot both succeed.
            row = conn.execute(
                """
                UPDATE transfers SET status = 'CANCELLED'
                WHERE id = %s AND status = 'PENDING'
                RETURNING *
                """,
                (transfer_id,),
            ).fetchone()
            if row is not None:
                return jsonify(transfer_to_dict(row))

            exists = conn.execute(
                "SELECT id FROM transfers WHERE id = %s", (transfer_id,)
            ).fetchone()
        if exists is None:
            return jsonify({"error": "transfer not found"}), 404
        return jsonify({"error": "only PENDING transfers can be cancelled"}), 409

    @app.get("/customers/<int:customer_id>/transfers")
    def list_customer_transfers(customer_id):
        status = request.args.get("status")
        if status is not None:
            status = status.upper()
            if status not in VALID_STATUSES:
                return jsonify(
                    {"error": "status must be one of PENDING, PAID, FAILED, CANCELLED"}
                ), 400

        query = "SELECT * FROM transfers WHERE customer_id = %s"
        params = [customer_id]
        if status:
            query += " AND status = %s"
            params.append(status)
        query += " ORDER BY created_at DESC, id DESC"

        with get_connection() as conn:
            customer = conn.execute(
                "SELECT id FROM customers WHERE id = %s", (customer_id,)
            ).fetchone()
            if customer is None:
                return jsonify({"error": "customer not found"}), 404
            rows = conn.execute(query, params).fetchall()
        return jsonify([transfer_to_dict(r) for r in rows])

    return app