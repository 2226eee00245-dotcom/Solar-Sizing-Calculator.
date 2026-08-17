"""
Main Flask application.

Serves the static frontend and mounts the REST API. All engineering
calculations live in backend/calculations/* and are orchestrated through
backend/services/* — this file only wires things together.
"""

import os
import sys

from flask import Flask, send_from_directory
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)  # make routes/, services/, calculations/ importable

from database.database import init_db  # noqa: E402
from routes.calculator_routes import bp as calculator_bp  # noqa: E402
from routes.location_routes import bp as reference_bp  # noqa: E402
from routes.report_routes import bp as report_bp  # noqa: E402

FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")


def create_app():
    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
    CORS(app)

    init_db()

    app.register_blueprint(calculator_bp, url_prefix="/api")
    app.register_blueprint(reference_bp, url_prefix="/api")
    app.register_blueprint(report_bp, url_prefix="/api")

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/calculator")
    def calculator():
        return send_from_directory(FRONTEND_DIR, "calculator.html")

    @app.get("/results")
    def results():
        return send_from_directory(FRONTEND_DIR, "results.html")

    @app.get("/about")
    def about():
        return send_from_directory(FRONTEND_DIR, "about.html")

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
