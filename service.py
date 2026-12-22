from datetime import datetime, timezone
from db import connection

class NotFound(Exception):
    pass

class Conflict(Exception):
    pass

def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

def list_tickets(priority: str | None = None, status: str | None = None, q: str | None = None):
    clauses = []
    params = []
    if priority is not None:
        clauses.append("priority=?")
        params.append(priority)
    if status is not None:
        clauses.append("status=?")
        params.append(status)
    if q is not None and q.strip():
        clauses.append("LOWER(title) LIKE ? ESCAPE '\\'")
        params.append(f"%{_escape_like(q.strip().lower())}%")

    sql = "SELECT * FROM tickets"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id DESC"

    with connection() as conn:
        rows = conn.execute(sql, tuple(params))
        return [dict(r) for r in rows]

def get_stats():
    with connection() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status='open' THEN 1 ELSE 0 END), 0) AS open,
                COALESCE(SUM(CASE WHEN status='closed' THEN 1 ELSE 0 END), 0) AS closed,
                COALESCE(SUM(CASE WHEN priority='high' THEN 1 ELSE 0 END), 0) AS high
            FROM tickets
        """).fetchone()
        return dict(row)

def create_ticket(title: str, priority: str = "normal"):
    with connection() as conn:
        cursor = conn.execute(
            "INSERT INTO tickets(title, priority) VALUES (?, ?)",
            (title, priority),
        )
        return dict(conn.execute("SELECT * FROM tickets WHERE id=?", (cursor.lastrowid,)).fetchone())

def get_ticket(ticket_id: int):
    with connection() as conn:
        row = conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row:
            raise NotFound()
        return dict(row)

def update_ticket(ticket_id: int, title: str, priority: str = "normal"):
    with connection() as conn:
        if not conn.execute(
            "UPDATE tickets SET title=?, priority=? WHERE id=?",
            (title, priority, ticket_id),
        ).rowcount:
            raise NotFound()
        return dict(conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone())

def close_ticket(ticket_id: int, resolution_note: str | None = None):
    closed_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    with connection() as conn:
        cursor = conn.execute(
            "UPDATE tickets SET status='closed', resolution_note=?, closed_at=? WHERE id=? AND status='open'",
            (resolution_note, closed_at, ticket_id),
        )
        if not cursor.rowcount:
            if not conn.execute("SELECT 1 FROM tickets WHERE id=?", (ticket_id,)).fetchone():
                raise NotFound()
            raise Conflict()
        return dict(conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone())

def delete_ticket(ticket_id: int):
    with connection() as conn:
        if not conn.execute("DELETE FROM tickets WHERE id=?", (ticket_id,)).rowcount:
            raise NotFound()
