"""SQLite initialisation and seeding from the CSV data files."""

import csv
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, "backend", "database", "solar_data.db")
DATA_DIR = os.path.join(BASE_DIR, "data")

SCHEMA = """
CREATE TABLE IF NOT EXISTS locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    district TEXT UNIQUE NOT NULL,
    latitude REAL,
    longitude REAL,
    peak_sun_hours REAL,
    solar_irradiance REAL
);
CREATE TABLE IF NOT EXISTS panels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer TEXT,
    model TEXT,
    wattage REAL,
    efficiency REAL,
    length_m REAL,
    width_m REAL,
    area_m2 REAL
);
CREATE TABLE IF NOT EXISTS inverters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer TEXT,
    model TEXT,
    capacity_kw REAL,
    efficiency REAL
);
CREATE TABLE IF NOT EXISTS tariffs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    minimum_unit REAL,
    maximum_unit REAL,
    rate_bdt REAL
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _seed_csv(conn, table, filename, columns):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [tuple(r[c] for c in columns) for r in reader]
    placeholders = ",".join("?" * len(columns))
    conn.executemany(
        f"INSERT OR IGNORE INTO {table} ({','.join(columns)}) VALUES ({placeholders})",
        rows,
    )


def init_db():
    """Create tables and seed from CSVs when empty."""
    conn = get_connection()
    try:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM locations").fetchone()[0] == 0:
            _seed_csv(conn, "locations", "locations.csv",
                      ["district", "latitude", "longitude",
                       "peak_sun_hours", "solar_irradiance"])
            _seed_csv(conn, "panels", "panel_database.csv",
                      ["manufacturer", "model", "wattage", "efficiency",
                       "length_m", "width_m", "area_m2"])
            _seed_csv(conn, "inverters", "inverter_database.csv",
                      ["manufacturer", "model", "capacity_kw", "efficiency"])
            _seed_csv(conn, "tariffs", "tariff_data.csv",
                      ["category", "minimum_unit", "maximum_unit", "rate_bdt"])
        conn.commit()
    finally:
        conn.close()


def query_all(sql, params=()):
    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def query_one(sql, params=()):
    conn = get_connection()
    try:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
