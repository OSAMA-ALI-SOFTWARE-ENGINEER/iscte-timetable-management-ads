import glob
from app.repository import Repository
from app.domain import quality_metrics
repo = Repository("data/timetable.db")
for path in sorted(glob.glob("data/real/**/*.csv", recursive=True)):
    text = open(path, encoding="utf-8-sig", errors="replace").read()
    if "Caracteriza" in path or "Classrooms" in path:
        print(path, "rooms:", repo.import_classrooms_csv(text))
    else:
        print(path, "lessons:", repo.import_timetable_csv(text))
rooms = {r.name: r for r in repo.classrooms()}
m = quality_metrics(repo.all_lessons(), rooms)
print({k: v for k, v in m.items() if not isinstance(v, list)})
print("sample conflicts:", [(a.room, a.date, a.unit, b.unit) for a, b in m["conflict_pairs"][:3]])
