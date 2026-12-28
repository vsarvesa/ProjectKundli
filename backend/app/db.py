"""SQLite persistence for Kundli profiles and match history."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "kundli.db")


def _get_conn() -> sqlite3.Connection:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                gender TEXT NOT NULL DEFAULT 'unspecified',
                dob TEXT NOT NULL,
                tob TEXT NOT NULL,
                pob TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                timezone TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS match_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person1_name TEXT NOT NULL,
                person2_name TEXT NOT NULL,
                total_points REAL NOT NULL,
                verdict TEXT NOT NULL,
                rating TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def list_profiles() -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute("SELECT * FROM profiles ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def get_profile(profile_id: int) -> dict | None:
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = ?", (profile_id,)).fetchone()
        return dict(row) if row else None


def create_profile(data: dict) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    with _get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO profiles (name, gender, dob, tob, pob, latitude, longitude, timezone, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"],
                data.get("gender", "unspecified"),
                data["dob"],
                data["tob"],
                data["pob"],
                data["latitude"],
                data["longitude"],
                data["timezone"],
                now,
            ),
        )
        conn.commit()
        return get_profile(cur.lastrowid)


def update_profile(profile_id: int, data: dict) -> dict | None:
    with _get_conn() as conn:
        cur = conn.execute(
            """
            UPDATE profiles
            SET name = ?, gender = ?, dob = ?, tob = ?, pob = ?, latitude = ?, longitude = ?, timezone = ?
            WHERE id = ?
            """,
            (
                data["name"],
                data.get("gender", "unspecified"),
                data["dob"],
                data["tob"],
                data["pob"],
                data["latitude"],
                data["longitude"],
                data["timezone"],
                profile_id,
            ),
        )
        conn.commit()
        if cur.rowcount == 0:
            return None
        return get_profile(profile_id)


def delete_profile(profile_id: int) -> bool:
    with _get_conn() as conn:
        cur = conn.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
        conn.commit()
        return cur.rowcount > 0


def save_match_history(result: dict) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    rating = result.get("indicator", {}).get("rating", result.get("verdict", ""))
    with _get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO match_history (person1_name, person2_name, total_points, verdict, rating, result_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result["person1"]["name"],
                result["person2"]["name"],
                result["total_points"],
                result["verdict"],
                rating,
                json.dumps(result),
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM match_history WHERE id = ?", (cur.lastrowid,)).fetchone()
        item = dict(row)
        item["result"] = json.loads(item.pop("result_json"))
        return item


def list_match_history(limit: int = 25) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM match_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        out = []
        for r in rows:
            item = dict(r)
            item["result"] = json.loads(item.pop("result_json"))
            out.append(item)
        return out


def delete_match_history(match_id: int) -> bool:
    with _get_conn() as conn:
        cur = conn.execute("DELETE FROM match_history WHERE id = ?", (match_id,))
        conn.commit()
        return cur.rowcount > 0
