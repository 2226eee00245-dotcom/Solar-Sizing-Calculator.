"""PDF report endpoints: POST /api/report, GET /api/report/<filename>."""

import os

from flask import Blueprint, jsonify, request, send_from_directory

from services.report_service import generate_report, REPORT_DIR

bp = Blueprint("report", __name__)


@bp.post("/report")
def create_report():
    payload = request.get_json(force=True) or {}
    result = payload.get("result")
    if not result:
        return jsonify({"error": "Request must include the calculation 'result' object"}), 400
    project_name = payload.get("project_name", "Rooftop Solar PV Project")
    try:
        filename = generate_report(result, project_name)
        return jsonify({"report_url": f"/api/report/{filename}",
                        "filename": filename})
    except Exception as e:
        return jsonify({"error": f"Report generation failed: {e}"}), 500


@bp.get("/report/<path:filename>")
def download_report(filename):
    if not filename.endswith(".pdf") or not os.path.exists(
            os.path.join(REPORT_DIR, filename)):
        return jsonify({"error": "Report not found"}), 404
    return send_from_directory(REPORT_DIR, filename, as_attachment=True)
