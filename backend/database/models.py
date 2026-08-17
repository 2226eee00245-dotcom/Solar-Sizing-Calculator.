"""Thin data-access helpers over the SQLite tables."""

from database.database import query_all, query_one


def get_locations():
    return query_all(
        "SELECT district, latitude, longitude, peak_sun_hours, solar_irradiance "
        "FROM locations ORDER BY district")


def get_location(district):
    return query_one(
        "SELECT district, latitude, longitude, peak_sun_hours, solar_irradiance "
        "FROM locations WHERE LOWER(district) = LOWER(?)", (district,))


def get_panels():
    return query_all(
        "SELECT manufacturer, model, wattage, efficiency, length_m, width_m, area_m2 "
        "FROM panels ORDER BY wattage")


def get_inverters():
    return query_all(
        "SELECT manufacturer, model, capacity_kw, efficiency "
        "FROM inverters ORDER BY capacity_kw")


def get_tariffs():
    return query_all(
        "SELECT category, minimum_unit, maximum_unit, rate_bdt "
        "FROM tariffs ORDER BY category, minimum_unit")
