#!/usr/bin/env python3
"""Offline-ready VFX Studio Production Tracker server.

Uses only Python standard library and SQLite.
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json
import sqlite3
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "vfx_studio.db"
CLIENT_DIR = ROOT / "client"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                status TEXT NOT NULL,
                due_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                shot_code TEXT NOT NULL,
                department TEXT NOT NULL,
                status TEXT NOT NULL,
                artist TEXT,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
            )
            """
        )
        conn.commit()


class VFXHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(CLIENT_DIR), **kwargs)

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/projects":
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                projects = [dict(row) for row in conn.execute("SELECT * FROM projects ORDER BY id DESC")]
            return self._send_json(projects)

        if parsed.path == "/api/shots":
            query = parse_qs(parsed.query)
            project_id = query.get("project_id", [None])[0]
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                if project_id:
                    shots = [
                        dict(row)
                        for row in conn.execute(
                            "SELECT * FROM shots WHERE project_id = ? ORDER BY id DESC", (project_id,)
                        )
                    ]
                else:
                    shots = [dict(row) for row in conn.execute("SELECT * FROM shots ORDER BY id DESC")]
            return self._send_json(shots)

        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/projects":
            payload = self._read_json()
            required = ["name", "status"]
            if any(not payload.get(field) for field in required):
                return self._send_json({"error": "Missing required fields: name, status"}, status=400)

            with sqlite3.connect(DB_PATH) as conn:
                cursor = conn.execute(
                    "INSERT INTO projects (name, status, due_date) VALUES (?, ?, ?)",
                    (payload["name"], payload["status"], payload.get("due_date")),
                )
                conn.commit()
                project_id = cursor.lastrowid
            return self._send_json({"message": "Project created", "id": project_id}, status=201)

        if self.path == "/api/shots":
            payload = self._read_json()
            required = ["project_id", "shot_code", "department", "status"]
            if any(not payload.get(field) for field in required):
                return self._send_json(
                    {"error": "Missing required fields: project_id, shot_code, department, status"}, status=400
                )

            with sqlite3.connect(DB_PATH) as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO shots (project_id, shot_code, department, status, artist, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        payload["project_id"],
                        payload["shot_code"],
                        payload["department"],
                        payload["status"],
                        payload.get("artist"),
                        payload.get("notes"),
                    ),
                )
                conn.commit()
                shot_id = cursor.lastrowid
            return self._send_json({"message": "Shot created", "id": shot_id}, status=201)

        self._send_json({"error": "Not found"}, status=404)


def run(host="0.0.0.0", port=8080):
    init_db()
    server = HTTPServer((host, port), VFXHandler)
    print(f"VFX Studio Tracker running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
