"""Repository layer: SQLite persistence and CSV import (Feature group 1)."""
import csv
import io
import sqlite3

from .domain import Classroom, Lesson

SCHEMA = """
CREATE TABLE IF NOT EXISTS classrooms (
    name TEXT PRIMARY KEY, building TEXT, normal_capacity INTEGER,
    exam_capacity INTEGER, features TEXT);
CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT, course TEXT, unit TEXT, shift TEXT,
    class_group TEXT, enrolled INTEGER, weekday TEXT, start TEXT, end TEXT,
    date TEXT, requested_features TEXT, room TEXT, capacity INTEGER,
    actual_features TEXT);
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY, password TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, created TEXT);
"""


class Repository:
    def __init__(self, db_path="data/timetable.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self._seed_users()

    def _seed_users(self):
        seed = [("admin", "admin123", "administrator"),
                ("teacher", "teacher123", "teacher"),
                ("student", "student123", "student")]
        self.conn.executemany(
            "INSERT OR IGNORE INTO users VALUES (?,?,?)", seed)
        self.conn.commit()

    # ---------- CSV import ----------
    @staticmethod
    def _rows(text):
        reader = csv.reader(io.StringIO(text), delimiter=";")
        rows = [r for r in reader if any(c.strip() for c in r)]
        return rows[0], rows[1:] if rows else []

    def import_classrooms_csv(self, text: str) -> int:
        header, rows = self._rows(text)
        feature_names = [h.strip() for h in header[5:]]
        count = 0
        for r in rows:
            if len(r) < 3:
                continue
            def _int(v):
                try:
                    return int(float(str(v).strip()))
                except Exception:
                    return 0
            features = [feature_names[i] for i, v in enumerate(r[5:])
                        if i < len(feature_names) and str(v).strip().upper() == "X"]
            self.conn.execute(
                "INSERT OR REPLACE INTO classrooms VALUES (?,?,?,?,?)",
                (r[1].strip(), r[0].strip(), _int(r[2]), _int(r[3]),
                 ";".join(features)))
            count += 1
        self.conn.commit()
        return count

    def import_timetable_csv(self, text: str) -> int:
        header, rows = self._rows(text)
        idx = {h.strip().lower(): i for i, h in enumerate(header)}
        def col(r, *names):
            for n in names:
                i = idx.get(n.lower())
                if i is not None and i < len(r):
                    return r[i].strip()
            return ""
        def _int(v):
            try:
                return int(float(str(v).strip()))
            except Exception:
                return 0
        count = 0
        for r in rows:
            if len(r) < 5:
                continue
            self.conn.execute(
                """INSERT INTO lessons (course,unit,shift,class_group,enrolled,
                   weekday,start,end,date,requested_features,room,capacity,
                   actual_features) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (col(r, "Curso"), col(r, "Unidade de execução"), col(r, "Turno"),
                 col(r, "Turma"), _int(col(r, "Inscritos no turno")),
                 col(r, "Dia da Semana"), col(r, "Início"), col(r, "Fim"),
                 col(r, "Dia"),
                 col(r, "Características da sala pedida para a aula"),
                 col(r, "Sala da aula"), _int(col(r, "Lotação")),
                 col(r, "Características reais da sala")))
            count += 1
        self.conn.commit()
        return count

    # ---------- Queries ----------
    def classrooms(self):
        out = []
        for r in self.conn.execute("SELECT * FROM classrooms ORDER BY name"):
            out.append(Classroom(r["building"], r["name"], r["normal_capacity"],
                                 r["exam_capacity"],
                                 [f for f in r["features"].split(";") if f]))
        return out

    def lessons(self, course="", unit="", room="", weekday="", limit=500):
        sql = "SELECT * FROM lessons WHERE 1=1"
        args = []
        for field, value in (("course", course), ("unit", unit),
                             ("room", room), ("weekday", weekday)):
            if value:
                sql += f" AND {field} LIKE ?"
                args.append(f"%{value}%")
        sql += " ORDER BY date, start LIMIT ?"
        args.append(limit)
        out = []
        for r in self.conn.execute(sql, args):
            out.append(Lesson(r["course"], r["unit"], r["shift"], r["class_group"],
                              r["enrolled"], r["weekday"], r["start"], r["end"],
                              r["date"], r["requested_features"], r["room"],
                              r["capacity"], r["actual_features"]))
        return out

    def all_lessons(self):
        return self.lessons(limit=100000)

    def reassign_room(self, course, unit, shift, date, start, new_room):
        cur = self.conn.execute(
            """UPDATE lessons SET room=? WHERE course=? AND unit=? AND shift=?
               AND date=? AND start=?""",
            (new_room, course, unit, shift, date, start))
        self.conn.commit()
        return cur.rowcount

    def distinct(self, field):
        rows = self.conn.execute(
            f"SELECT DISTINCT {field} FROM lessons WHERE {field}<>'' ORDER BY {field}")
        return [r[0] for r in rows]

    # ---------- Users & notifications ----------
    def check_user(self, username, password):
        r = self.conn.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)).fetchone()
        return r["role"] if r else None

    def add_notification(self, message):
        self.conn.execute(
            "INSERT INTO notifications (message, created) VALUES (?, datetime('now'))",
            (message,))
        self.conn.commit()

    def notifications(self, limit=20):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM notifications ORDER BY id DESC LIMIT ?", (limit,))]

    def counts(self):
        c = self.conn.execute("SELECT COUNT(*) FROM classrooms").fetchone()[0]
        l = self.conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
        return {"classrooms": c, "lessons": l}
