"""Calculator endpoints: /api/calculate, /api/calculate/financial, /api/calculate/battery."""

from flask import Blueprint, jsonify, request

from services.solar_service import run_full_calculation
from services.financial_service import run_financial_analysis
from calculations.battery import calculate_battery
from utils.validators import validate_calculation_input

bp = Blueprint("calculator", __name__)


@bp.post("/calculate")
def calculate():
    try:
        inputs = validate_calculation_input(request.get_json(force=True))
        result = run_full_calculation(inputs)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:  # pragma: no cover - defensive
        return jsonify({"error": f"Calculation failed: {e}"}), 500


@bp.post("/calculate/financial")
def calculate_financial():
    try:
        return jsonify(run_financial_analysis(request.get_json(force=True)))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@bp.post("/calculate/battery")
def calculate_battery_route():
    try:
        payload = request.get_json(force=True) or {}
        if "monthly_consumption" not in payload:
            raise ValueError("Missing required field: 'monthly_consumption'")
        result = calculate_battery(
            float(payload["monthly_consumption"]),
            float(payload.get("backup_hours", 4.0)),
            float(payload.get("voltage", 48.0)),
            float(payload.get("dod", 0.80)),
            float(payload.get("efficiency", 0.95)))
        return jsonify(result or {})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
