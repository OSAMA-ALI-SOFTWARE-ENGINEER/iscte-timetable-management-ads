"""Generate UML-style diagrams (use case, class, component, deployment) as PNGs."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse


def box(ax, x, y, w, h, text, fc="#eef2f7", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                                fc=fc, ec="#1f3a5f", lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#1f3a5f", lw=1.2))


def canvas(title):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title(title, fontsize=13, fontweight="bold", color="#1f3a5f")
    return fig, ax


# Use case diagram
fig, ax = canvas("Use Case Diagram — ISCTE Timetable Management")
for i, (actor, y) in enumerate([("Administrator", 4.6), ("Teacher", 3.0), ("Student", 1.4)]):
    ax.add_patch(Ellipse((1.1, y), 1.6, 0.9, fc="#fff3cd", ec="#1f3a5f"))
    ax.text(1.1, y, actor, ha="center", va="center", fontsize=9)
cases = ["Import CSV data", "View & filter timetables", "Assess timetable quality",
         "Suggest / reassign rooms", "Export reports (CSV)", "Manage users & roles"]
for i, c in enumerate(cases):
    y = 5.2 - i * 0.85
    ax.add_patch(Ellipse((6.3, y), 4.6, 0.7, fc="#eef2f7", ec="#1f3a5f"))
    ax.text(6.3, y, c, ha="center", va="center", fontsize=9)
for y in [5.2, 4.35, 3.5, 2.65, 1.8]:
    arrow(ax, 1.9, 4.6, 4.1, y)
for y in [4.35, 3.5, 1.8]:
    arrow(ax, 1.9, 3.0, 4.1, y)
arrow(ax, 1.9, 1.4, 4.1, 4.35)
fig.savefig("docs/usecase.png", dpi=180, bbox_inches="tight")

# Class diagram (module view)
fig, ax = canvas("Class Diagram — Domain Model (Module View)")
box(ax, 0.4, 3.4, 2.8, 2.0, "Classroom\n─────────\nbuilding, name\nnormalCapacity\nexamCapacity\nfeatures[]")
box(ax, 4.0, 3.4, 2.8, 2.0, "Lesson\n─────────\ncourse, unit, shift\nenrolled, weekday\nstart, end, date\nrequestedFeatures")
box(ax, 7.6, 3.4, 2.0, 2.0, "User\n─────────\nusername\npassword\nrole")
box(ax, 2.2, 0.6, 5.6, 1.8, "Domain services (pure rules)\n─────────\nfind_room_conflicts() · quality_metrics()\nsuggest_rooms() · occupancy_rate() · feature_match()")
box(ax, 7.6, 0.6, 2.0, 1.8, "Notification\n─────────\nmessage\ncreated")
arrow(ax, 5.4, 3.4, 5.0, 2.4); arrow(ax, 1.8, 3.4, 3.2, 2.4)
ax.text(3.35, 4.5, "assigned to  1 ─── *", fontsize=9, color="#1f3a5f")
fig.savefig("docs/class.png", dpi=180, bbox_inches="tight")

# Component & connector view
fig, ax = canvas("Component-and-Connector View — Layered Architecture")
box(ax, 3.4, 4.8, 3.2, 0.9, "Browser (HTML/CSS)", fc="#fff3cd")
box(ax, 3.4, 3.5, 3.2, 0.9, "Presentation layer\nFlask routes (app/web.py)")
box(ax, 0.6, 1.9, 2.9, 0.9, "Domain layer\napp/domain.py")
box(ax, 6.5, 1.9, 2.9, 0.9, "Repository layer\napp/repository.py")
box(ax, 6.5, 0.5, 2.9, 0.9, "SQLite database\ndata/timetable.db", fc="#e2f5e2")
box(ax, 0.6, 0.5, 2.9, 0.9, "CSV files\n(course data)", fc="#e2f5e2")
arrow(ax, 5.0, 4.8, 5.0, 4.4); arrow(ax, 4.2, 3.5, 2.4, 2.8)
arrow(ax, 5.8, 3.5, 7.6, 2.8); arrow(ax, 8.0, 1.9, 8.0, 1.4)
arrow(ax, 2.0, 1.4, 6.5, 2.2)
fig.savefig("docs/component.png", dpi=180, bbox_inches="tight")

# Deployment (allocation view)
fig, ax = canvas("Deployment Diagram — Allocation View")
box(ax, 0.5, 2.2, 2.8, 2.2, "«device»\nUser workstation\n─────────\nWeb browser")
box(ax, 4.2, 2.2, 3.0, 2.2, "«execution environment»\nPython 3 + Flask\n─────────\nrun.py · app/web.py\napp/domain.py")
box(ax, 8.0, 2.2, 1.7, 2.2, "«artifact»\nSQLite DB\ntimetable.db", fc="#e2f5e2")
arrow(ax, 3.3, 3.3, 4.2, 3.3); ax.text(3.35, 3.55, "HTTP", fontsize=9)
arrow(ax, 7.2, 3.3, 8.0, 3.3); ax.text(7.25, 3.55, "SQL", fontsize=9)
fig.savefig("docs/deployment.png", dpi=180, bbox_inches="tight")
print("diagrams done")
