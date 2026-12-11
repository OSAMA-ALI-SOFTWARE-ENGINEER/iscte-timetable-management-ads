# Demo video script (≈3–4 minutes) — record your screen, narrate in English

Upload as **unlisted** on YouTube, then send me the link and I will regenerate the report PDF with it before you submit.

1. **Intro (20s):** "Hello, I am Osama Ali. This is my ADS project: ISCTE Timetable Management, a web application to import, visualise and improve ISCTE timetables."
2. **Run (15s):** Show the terminal: `pip install flask`, `python run.py`, open http://127.0.0.1:5000.
3. **Login (15s):** Log in as admin (admin/admin123). Mention the three roles: administrator, teacher, student.
4. **Import (40s):** Import page → import the classrooms catalog CSV, then the timetabling example CSV. Show the confirmation counts and the dashboard KPIs updating.
5. **Timetables (30s):** Filter by a course and by a classroom. Show the CSV export button.
6. **Quality (50s):** Open Quality: point to room conflicts, over-capacity lessons and average occupancy. Explain one conflict row.
7. **Allocation (50s):** Open Allocation: pick a problem lesson, show the suggested rooms (best fit: capacity + features + free), click one to reassign. Show the notification on the dashboard.
8. **Architecture (30s):** Briefly show the code folders: domain (pure rules + unit tests), repository (SQLite + CSV), web (Flask). Run the tests: `python -m unittest discover tests`.
9. **Close (15s):** "The architecture is layered for modifiability and testability, as documented in the report. Thank you."
