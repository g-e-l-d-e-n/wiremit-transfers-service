from flask import Flask, jsonify

from app.db import get_connection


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

    return app