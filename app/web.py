"""Presentation layer: Flask routes (thin controllers delegating to services)."""
import csv
import io
import os

from flask import (Flask, Response, redirect, render_template_string, request,
                   session, url_for)

from .domain import quality_metrics, suggest_rooms
from .repository import Repository

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE, "data", "timetable.db")

app = Flask(__name__)
app.secret_key = "ads-iscte-timetable-demo-key"
repo = Repository(DB_PATH)

LAYOUT = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ISCTE Timetable Management</title>
<style>body{font-family:system-ui,Arial,sans-serif;margin:0;background:#f4f6fa;color:#222}
nav{background:#1f3a5f;color:#fff;padding:12px 20px;display:flex;gap:16px;align-items:center}
nav a{color:#fff;text-decoration:none} nav b{font-size:18px}
main{max-width:1150px;margin:24px auto;padding:0 16px}
.card{background:#fff;border-radius:10px;padding:18px;margin-bottom:16px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
table{width:100%;border-collapse:collapse;font-size:14px} th,td{border-bottom:1px solid #e5e8ef;padding:6px 8px;text-align:left}
input,select,button{padding:8px 10px;border:1px solid #ccd;border-radius:6px}
button{background:#1f3a5f;color:#fff;border:none;cursor:pointer}
.kpi{display:inline-block;margin-right:26px}.kpi b{font-size:26px;color:#1f3a5f}
.badge{background:#ffe3e3;border-radius:4px;padding:1px 6px}.ok{background:#e2f5e2}
form.inline{display:inline}</style></head><body>
<nav><b>ISCTE Timetable Management</b>
<a href="/">Dashboard</a><a href="/timetables">Timetables</a><a href="/classrooms">Classrooms</a>
<a href="/quality">Quality</a><a href="/allocate">Allocation</a><a href="/import">Import</a>
<span style="margin-left:auto">{% if session.user %}{{session.user}} ({{session.role}}) · <a href="/logout">Logout</a>{% else %}<a href="/login">Login</a>{% endif %}</span></nav>
<main>{{ body|safe }}</main></body></html>"""


def page(body):
    return render_template_string(LAYOUT, body=body)


def require_login():
    return "user" in session


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = repo.check_user(request.form["username"], request.form["password"])
        if role:
            session["user"] = request.form["username"]
            session["role"] = role
            return redirect(url_for("dashboard"))
        return page("<div class='card'><p>Invalid credentials.</p><a href='/login'>Try again</a></div>")
    return page("""<div class='card'><h2>Login</h2>
    <form method="post"><input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>Login</button></form>
    <p>Demo accounts: admin/admin123 (administrator), teacher/teacher123, student/student123.</p></div>""")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("dashboard"))


@app.route("/")
def dashboard():
    counts = repo.counts()
    metrics = quality_metrics(repo.all_lessons(), {r.name: r for r in repo.classrooms()})
    notes = "".join(f"<li>{n['created']} — {n['message']}</li>" for n in repo.notifications(5))
    return page(f"""<div class='card'><h2>Dashboard</h2>
    <span class='kpi'><b>{counts['lessons']}</b><br>lessons</span>
    <span class='kpi'><b>{counts['classrooms']}</b><br>classrooms</span>
    <span class='kpi'><b>{metrics['average_occupancy']}%</b><br>avg occupancy</span>
    <span class='kpi'><b>{metrics['room_conflicts']}</b><br>room conflicts</span>
    <span class='kpi'><b>{metrics['over_capacity_count']}</b><br>over capacity</span></div>
    <div class='card'><h3>Recent notifications</h3><ul>{notes or '<li>No notifications yet.</li>'}</ul></div>""")


@app.route("/import", methods=["GET", "POST"])
def import_data():
    if not require_login() or session.get("role") == "student":
        return redirect(url_for("login"))
    msg = ""
    if request.method == "POST":
        kind = request.form.get("kind")
        f = request.files.get("file")
        if f:
            text = f.read().decode("utf-8-sig", errors="replace")
            n = (repo.import_classrooms_csv(text) if kind == "rooms"
                 else repo.import_timetable_csv(text))
            repo.add_notification(f"Imported {n} {'classrooms' if kind=='rooms' else 'lessons'} from {f.filename}")
            msg = f"<p>Imported <b>{n}</b> records.</p>"
    return page(f"""<div class='card'><h2>Import CSV data</h2>{msg}
    <form method="post" enctype="multipart/form-data">
    <select name="kind"><option value="rooms">Classrooms catalog</option>
    <option value="lessons">Timetabling example</option></select>
    <input type="file" name="file" accept=".csv" required><button>Import</button></form>
    <p>Expected formats: the two semicolon-separated CSV files from the ADS support materials.</p></div>""")


@app.route("/timetables")
def timetables():
    course = request.args.get("course", "")
    room = request.args.get("room", "")
    weekday = request.args.get("weekday", "")
    lessons = repo.lessons(course=course, room=room, weekday=weekday, limit=200)
    rows = "".join(
        f"<tr><td>{l.date}</td><td>{l.weekday}</td><td>{l.start}–{l.end}</td>"
        f"<td>{l.course}</td><td>{l.unit}</td><td>{l.shift}</td><td>{l.enrolled}</td>"
        f"<td>{l.room}</td></tr>" for l in lessons)
    return page(f"""<div class='card'><h2>Timetables</h2>
    <form><input name="course" placeholder="Course" value="{course}">
    <input name="room" placeholder="Classroom" value="{room}">
    <input name="weekday" placeholder="Weekday" value="{weekday}">
    <button>Filter</button> <a href="/export.csv?course={course}&room={room}&weekday={weekday}">Export CSV</a></form>
    <table><tr><th>Date</th><th>Weekday</th><th>Time</th><th>Course</th><th>Unit</th><th>Shift</th><th>Enrolled</th><th>Room</th></tr>{rows}</table></div>""")


@app.route("/classrooms")
def classrooms():
    rows = "".join(
        f"<tr><td>{r.building}</td><td>{r.name}</td><td>{r.normal_capacity}</td>"
        f"<td>{r.exam_capacity}</td><td>{', '.join(r.features[:6])}</td></tr>"
        for r in repo.classrooms())
    return page(f"""<div class='card'><h2>Classrooms</h2>
    <table><tr><th>Building</th><th>Room</th><th>Normal cap.</th><th>Exam cap.</th><th>Features</th></tr>{rows}</table></div>""")


@app.route("/quality")
def quality():
    lessons = repo.all_lessons()
    rooms = {r.name: r for r in repo.classrooms()}
    m = quality_metrics(lessons, rooms)
    conflict_rows = "".join(
        f"<tr><td>{a.room}</td><td>{a.date} {a.start}–{a.end}</td><td>{a.unit} ({a.shift})</td>"
        f"<td>{b.unit} ({b.shift})</td></tr>" for a, b in m["conflict_pairs"][:20])
    over_rows = "".join(
        f"<tr><td>{l.date}</td><td>{l.unit}</td><td>{l.enrolled}</td><td>{l.room}</td></tr>"
        for l in m["over_capacity"][:20])
    return page(f"""<div class='card'><h2>Timetable quality assessment</h2>
    <span class='kpi'><b>{m['total_lessons']}</b><br>lessons analysed</span>
    <span class='kpi'><b>{m['average_occupancy']}%</b><br>average occupancy</span>
    <span class='kpi'><b>{m['room_conflicts']}</b><br>room conflicts</span>
    <span class='kpi'><b>{m['over_capacity_count']}</b><br>over capacity</span>
    <span class='kpi'><b>{m['feature_miss_count']}</b><br>feature mismatches</span></div>
    <div class='card'><h3>Room double-bookings</h3>
    <table><tr><th>Room</th><th>When</th><th>Lesson A</th><th>Lesson B</th></tr>{conflict_rows or '<tr><td colspan=4>None</td></tr>'}</table></div>
    <div class='card'><h3>Lessons exceeding room capacity</h3>
    <table><tr><th>Date</th><th>Unit</th><th>Enrolled</th><th>Room</th></tr>{over_rows or '<tr><td colspan=4>None</td></tr>'}</table></div>""")


@app.route("/allocate", methods=["GET", "POST"])
def allocate():
    lessons = repo.all_lessons()
    rooms = repo.classrooms()
    rooms_by_name = {r.name: r for r in rooms}
    m = quality_metrics(lessons, rooms_by_name)
    problem = m["over_capacity"][:10] + [a for a, _ in m["conflict_pairs"][:10]]
    blocks = ""
    for les in problem[:10]:
        sugg = suggest_rooms(les, rooms, lessons)
        sugg_html = "".join(
            f"""<form class='inline' method="post"><input type="hidden" name="course" value="{les.course}">
            <input type="hidden" name="unit" value="{les.unit}"><input type="hidden" name="shift" value="{les.shift}">
            <input type="hidden" name="date" value="{les.date}"><input type="hidden" name="start" value="{les.start}">
            <button name="room" value="{r.name}">{r.name} (cap {r.normal_capacity})</button></form> """
            for r in sugg)
        blocks += (f"<div class='card'><b>{les.unit}</b> ({les.shift}) — {les.date} {les.start}–{les.end}, "
                   f"{les.enrolled} students, current room <span class='badge'>{les.room}</span><br>"
                   f"Suggested rooms: {sugg_html or 'none free that fits'}</div>")
    if request.method == "POST":
        if session.get("role") not in ("administrator", "teacher"):
            return redirect(url_for("login"))
        n = repo.reassign_room(request.form["course"], request.form["unit"],
                               request.form["shift"], request.form["date"],
                               request.form["start"], request.form["room"])
        repo.add_notification(f"Lesson {request.form['unit']} reassigned to {request.form['room']}")
        return redirect(url_for("allocate"))
    return page(f"<h2>Classroom allocation optimisation</h2>{blocks or '<div class=card>No allocation problems detected. Import data first.</div>'}")


@app.route("/export.csv")
def export_csv():
    lessons = repo.lessons(course=request.args.get("course", ""),
                           room=request.args.get("room", ""),
                           weekday=request.args.get("weekday", ""), limit=100000)
    out = io.StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow(["Curso", "Unidade de execução", "Turno", "Turma", "Inscritos no turno",
                "Dia da Semana", "Início", "Fim", "Dia", "Sala da aula"])
    for l in lessons:
        w.writerow([l.course, l.unit, l.shift, l.class_group, l.enrolled,
                    l.weekday, l.start, l.end, l.date, l.room])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=timetable-export.csv"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
