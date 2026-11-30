"""Persist callback submissions and rate limits in PostgreSQL or SQLite."""
from __future__ import annotations
import hashlib
import hmac
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "contact_submissions.db"
RATE_LIMIT_WINDOW_SECONDS = 900
RATE_LIMIT_MAX_REQUESTS = 5

def _database_url() -> str:
    url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL") or ""
    return "postgresql://" + url[len("postgres://"):] if url.startswith("postgres://") else url

def _sqlite_path() -> Path:
    return Path(os.environ.get("FCCE_DB_PATH", DEFAULT_DB_PATH))

def _postgres_connect():
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError("PostgreSQL configured but psycopg is not installed") from exc
    return psycopg.connect(_database_url(), connect_timeout=10)

def _sqlite_connect() -> sqlite3.Connection:
    path = _sqlite_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    if _database_url():
        with _postgres_connect() as conn, conn.cursor() as cursor:
            cursor.execute("""CREATE TABLE IF NOT EXISTS contact_submissions (
                id BIGSERIAL PRIMARY KEY, name TEXT NOT NULL, organisation TEXT, email TEXT NOT NULL,
                phone TEXT, address TEXT, city TEXT, country TEXT, service TEXT, message TEXT NOT NULL,
                created_at TEXT NOT NULL)""")
            for column in ("address", "city", "country"):
                cursor.execute(f"ALTER TABLE contact_submissions ADD COLUMN IF NOT EXISTS {column} TEXT")
            cursor.execute("""CREATE TABLE IF NOT EXISTS contact_rate_limits (
                ip_hash TEXT PRIMARY KEY, window_start DOUBLE PRECISION NOT NULL, attempts INTEGER NOT NULL)""")
        return
    with _sqlite_connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS contact_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, organisation TEXT, email TEXT NOT NULL,
            phone TEXT, address TEXT, city TEXT, country TEXT, service TEXT, message TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(contact_submissions)")}
        for column in ("address", "city", "country"):
            if column not in existing:
                conn.execute(f"ALTER TABLE contact_submissions ADD COLUMN {column} TEXT")
        conn.execute("""CREATE TABLE IF NOT EXISTS contact_rate_limits (
            ip_hash TEXT PRIMARY KEY, window_start REAL NOT NULL, attempts INTEGER NOT NULL)""")
        conn.commit()

def is_rate_limited(client_ip: str | None) -> bool:
    if not client_ip:
        raise ValueError("A client IP address is required for contact rate limiting")
    init_db()
    secret = os.environ.get("RATE_LIMIT_SECRET") or _database_url() or "local-development-only"
    ip_hash = hmac.new(secret.encode(), client_ip.encode(), hashlib.sha256).hexdigest()
    now = time.time()
    if _database_url():
        with _postgres_connect() as conn, conn.cursor() as cursor:
            cursor.execute("""INSERT INTO contact_rate_limits(ip_hash, window_start, attempts)
                VALUES (%s, %s, 1) ON CONFLICT (ip_hash) DO UPDATE SET
                window_start = CASE WHEN %s-contact_rate_limits.window_start >= %s THEN %s ELSE contact_rate_limits.window_start END,
                attempts = CASE WHEN %s-contact_rate_limits.window_start >= %s THEN 1 ELSE contact_rate_limits.attempts+1 END
                RETURNING attempts""", (ip_hash, now, now, RATE_LIMIT_WINDOW_SECONDS, now, now, RATE_LIMIT_WINDOW_SECONDS))
            attempts = int(cursor.fetchone()[0])
            cursor.execute("DELETE FROM contact_rate_limits WHERE window_start < %s", (now-RATE_LIMIT_WINDOW_SECONDS,))
        return attempts > RATE_LIMIT_MAX_REQUESTS
    with _sqlite_connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""INSERT INTO contact_rate_limits(ip_hash, window_start, attempts)
            VALUES (?, ?, 1) ON CONFLICT(ip_hash) DO UPDATE SET
            window_start = CASE WHEN ?-contact_rate_limits.window_start >= ? THEN ? ELSE contact_rate_limits.window_start END,
            attempts = CASE WHEN ?-contact_rate_limits.window_start >= ? THEN 1 ELSE contact_rate_limits.attempts+1 END""",
            (ip_hash, now, now, RATE_LIMIT_WINDOW_SECONDS, now, now, RATE_LIMIT_WINDOW_SECONDS))
        row = conn.execute("SELECT attempts FROM contact_rate_limits WHERE ip_hash=?", (ip_hash,)).fetchone()
        conn.execute("DELETE FROM contact_rate_limits WHERE window_start < ?", (now-RATE_LIMIT_WINDOW_SECONDS,))
        conn.commit()
        return int(row["attempts"]) > RATE_LIMIT_MAX_REQUESTS

def save_submission(*, name: str, email: str, message: str, organisation: str = "", phone: str = "",
                    address: str = "", city: str = "", country: str = "", service: str = "") -> int:
    init_db()
    values = (name, organisation, email, phone, address, city, country, service, message,
              datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if _database_url():
        with _postgres_connect() as conn, conn.cursor() as cursor:
            cursor.execute("""INSERT INTO contact_submissions
                (name, organisation, email, phone, address, city, country, service, message, created_at)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""", values)
            return int(cursor.fetchone()[0])
    with _sqlite_connect() as conn:
        cursor = conn.execute("""INSERT INTO contact_submissions
            (name, organisation, email, phone, address, city, country, service, message, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)""", values)
        conn.commit()
        return int(cursor.lastrowid)

def count_submissions() -> int:
    init_db()
    if _database_url():
        with _postgres_connect() as conn, conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM contact_submissions")
            return int(cursor.fetchone()[0])
    with _sqlite_connect() as conn:
        return int(conn.execute("SELECT COUNT(*) AS n FROM contact_submissions").fetchone()["n"])
