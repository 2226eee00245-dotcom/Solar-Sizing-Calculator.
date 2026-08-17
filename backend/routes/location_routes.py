"""Reference-data endpoints: locations, panels, inverters, tariffs."""

from flask import Blueprint, jsonify

from database import models

bp = Blueprint("reference", __name__)


@bp.get("/locations")
def locations():
    return jsonify(models.get_locations())


@bp.get("/panels")
def panels():
    return jsonify(models.get_panels())


@bp.get("/inverters")
def inverters():
    return jsonify(models.get_inverters())


@bp.get("/tariffs")
def tariffs():
    return jsonify(models.get_tariffs())
