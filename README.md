# ISCTE Timetable Management — ADS Project 1

Web application to import, manage and visualise ISCTE course timetables and
classrooms, assess timetable quality, and optimise classroom allocation.
Developed for the ADS (Arquitetura e Desenho de Software) course project.

## Implemented feature subset (from the project brief)
1. **Data import & management** — CSV import of the classrooms catalog and the
   timetabling example; structured SQLite storage; browse classrooms/lessons.
2. **Timetable visualisation** — filterable timetable views (course, classroom,
   weekday) with a dashboard of key indicators.
3. **Timetable quality assessment** — room double-booking detection, occupancy
   vs. capacity, requested-vs-actual room feature mismatches, aggregate metrics.
4. **Classroom allocation optimisation** — best-fit room suggestions (capacity +
   features + availability) with one-click manual reassignment.
5. **User management** — login with administrator / teacher / student roles.
6. **Notifications** — in-app notification log for imports and reallocations.
7. **Reporting & export** — quality report page and CSV export of filtered
   timetables.

## Architecture
Layered architecture (see `docs/` for UML views):
- `app/domain.py` — entities and pure business rules (conflicts, metrics, suggestions).
- `app/repository.py` — SQLite persistence and CSV import (repository pattern).
- `app/web.py` — Flask presentation layer (thin controllers).
- `tests/` — unit tests for the domain rules.

## Build & run
Requirements: Python 3.10+.

```bash
pip install flask
python run.py
```

Open http://127.0.0.1:5000 — demo logins: `admin/admin123`,
`teacher/teacher123`, `student/student123`.

Then use **Import** to load the two CSV files from the course support
materials (classrooms catalog first, then the timetabling example), and explore
Dashboard → Timetables → Quality → Allocation.

## Tests
```bash
python -m unittest discover tests
```

## Process
Developed iteratively (Scrum-style sprints: backlog → increments → review).
All artefacts (source code, documentation, report) are kept in this repository.
