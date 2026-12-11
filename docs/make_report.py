"""Generate the ADS project report PDF (fpdf2). Usage: python docs/make_report.py [video_url]"""
import sys

from fpdf import FPDF

VIDEO_URL = sys.argv[1] if len(sys.argv) > 1 else "[INSERT VIDEO LINK HERE]"


class Report(FPDF):
    def header(self):
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(90, 90, 90)
        self.cell(0, 6, "ADS - Arquitetura e Desenho de Software - ISCTE Timetable Management", align="C")
        self.ln(8)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 6, f"Page {self.page_no()}", align="C")

    def h1(self, text):
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(31, 58, 95)
        self.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def h2(self, text):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(31, 58, 95)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)

    def p(self, text):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 10.5)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullets(self, items):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 10.5)
        for it in items:
            self.set_x(self.l_margin)
            self.multi_cell(0, 5.5, f"  -  {it}")
        self.ln(2)

    def figure(self, path, caption, w=165):
        self.image(path, w=w)
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 6, caption, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)


pdf = Report()
pdf.set_auto_page_break(True, margin=15)
pdf.add_page()

pdf.set_font("Helvetica", "B", 22)
pdf.set_text_color(31, 58, 95)
pdf.multi_cell(0, 11, "ISCTE Timetable Management\nSoftware Architecture Report")
pdf.ln(4)
pdf.set_font("Helvetica", "", 12)
pdf.set_text_color(0, 0, 0)
pdf.multi_cell(0, 7, "ADS - Arquitetura e Desenho de Software (2026/2027)\n"
                      "Project 1 - Gestão de Horários\n\n"
                      "Student: Osama Ali - Master's in Computer Engineering, Iscte\n"
                      "Submission: individual (see Section 8)\n\n"
                      f"Demonstration video: {VIDEO_URL}\n"
                      "Source code: https://github.com/OSAMA-ALI-SOFTWARE-ENGINEER/iscte-timetable-management-ads")
pdf.ln(6)

pdf.h1("1. Introduction")
pdf.p("This report presents the design and implementation of a web application for managing "
      "ISCTE course timetables and classrooms (ADS Project 1). The system imports the official "
      "CSV data (classrooms catalog and timetabling example), stores it in a structured way, and "
      "provides timetable visualisation, quality assessment and classroom-allocation optimisation. "
      "The report follows the course's architecture documentation guidance: it states the "
      "quality-attribute requirements, justifies the architectural style, patterns and tactics, "
      "presents the standard architecture views (module, component-and-connector, allocation), "
      "and evaluates the trade-offs of the decisions taken.")

pdf.h1("2. Requirements and Implemented Scope")
pdf.p("The project brief defines nine feature groups and asks each group to implement a subset "
      "focused on the core functionalities. The implemented subset covers seven of the nine groups:")
pdf.bullets([
    "Data import & management: CSV import of both course files; SQLite storage; browse/edit support via reallocation.",
    "Timetable visualisation: filterable views by course, classroom and weekday; dashboard indicators.",
    "Timetable quality assessment: room double-booking detection, occupancy vs. capacity, requested-vs-actual feature mismatches.",
    "Classroom allocation optimisation: best-fit suggestions (capacity + features + availability) with manual reassignment.",
    "User management: authentication with administrator, teacher and student roles.",
    "Notifications: in-app notification log for imports and reallocations.",
    "Reporting & export: quality report page and CSV export of filtered timetables.",
])
pdf.p("Out of scope for this increment: integration with ISCTE's student information system "
      "(group 8), which requires institutional APIs, and email delivery of notifications "
      "(group 6 is implemented as an in-app log). These exclusions are recorded as future work "
      "in the product backlog (Section 7).")
pdf.figure("docs/usecase.png", "Figure 1 - Use case diagram (actors and main use cases).")

pdf.h1("3. Quality Attributes and Architectural Drivers")
pdf.p("Following the quality-attribute modelling approach studied in the course, the architecture "
      "was driven by concrete scenarios for the most relevant quality attributes:")
pdf.bullets([
    "Modifiability: adding a new quality metric (e.g. teacher workload) should require changes only in the domain layer, without touching routes or persistence.",
    "Testability: business rules (conflicts, occupancy, suggestions) must be testable in isolation, without a web server or database.",
    "Usability: a coordinator must find a conflicting lesson and a suitable replacement room in under a minute, through filters and one-click reassignment.",
    "Performance: importing the full timetabling example (thousands of lessons) and computing quality metrics must complete in seconds on commodity hardware.",
    "Interoperability: data enters and leaves through the institution's CSV formats, so the system fits existing ISCTE workflows.",
    "Security (basic): only authenticated users with administrator/teacher roles may import data or reallocate rooms.",
])

pdf.h1("4. Architecture Design")
pdf.h2("4.1 Architectural style")
pdf.p("A layered architecture was selected, with three layers: presentation (Flask routes), "
      "domain (entities and pure business rules) and repository (SQLite persistence and CSV "
      "import). Layering directly supports the modifiability and testability scenarios: the "
      "domain layer has no framework or I/O dependencies, so rules evolve and are unit-tested "
      "independently; the repository pattern isolates the storage technology, allowing a future "
      "migration to a client-server database without changing business logic.")
pdf.h2("4.2 Patterns and tactics")
pdf.bullets([
    "Repository pattern (Fowler): mediates between domain and data mapping; all SQL is confined to repository.py.",
    "Layered / n-tier style (Richards & Ford): separation of concerns with strict downward dependencies.",
    "Tactics for modifiability: separation of concerns, encapsulation of volatile decisions (CSV column mapping, conflict rules) behind small interfaces.",
    "Tactics for testability: pure functions over dataclasses; dependency injection of the repository into the web layer.",
    "Tactics for usability: progressive disclosure (dashboard KPIs first, details on demand), immediate feedback on import/reallocation, role-based hiding of write actions.",
    "Tactics for performance: indexed in-memory aggregation over imported data; bounded result sets in list views.",
])
pdf.figure("docs/component.png", "Figure 2 - Component-and-connector view of the layered architecture.")
pdf.h2("4.3 Module view")
pdf.p("The domain model centres on two entities, Classroom and Lesson, mirroring the two CSV "
      "sources, plus User and Notification for access control and the notification log. All "
      "quality and allocation logic is expressed as pure functions over these entities.")
pdf.figure("docs/class.png", "Figure 3 - Class diagram (module view) of the domain model.")
pdf.h2("4.4 Allocation view")
pdf.p("The system is deployed as a single Python process serving HTTP, with an embedded SQLite "
      "database - a deliberate simplicity trade-off for a course project: zero-install "
      "deployment maximises reproducibility of the build/run instructions, while the repository "
      "boundary keeps a future multi-tier deployment possible.")
pdf.figure("docs/deployment.png", "Figure 4 - Deployment diagram (allocation view).")

pdf.h1("5. Implementation")
pdf.p("The application is implemented in Python (Flask) with SQLite. The CSV importer is "
      "tolerant to column ordering (header-driven mapping) and to the semicolon-separated "
      "format of the course files, including the classroom feature flags marked with 'X'. "
      "The quality engine detects three classes of problems: room double-bookings (same room, "
      "overlapping date/time), capacity violations (enrolled students above room capacity) and "
      "feature mismatches (requested room characteristics not present in the assigned room). "
      "The allocation engine ranks candidate rooms by best fit - smallest sufficient capacity "
      "first - among rooms that satisfy the requested features and are free at the lesson time; "
      "reassignment is a single click and is recorded in the notification log.")
pdf.p("Build and run instructions are provided in the README of the submission package "
      "(pip install flask; python run.py).")
pdf.h2("5.1 Results on the official course data")
pdf.p("The system was exercised with the two official CSV files from the course support "
      "materials: 131 classrooms imported from the classrooms catalog and 26,019 lessons "
      "from the timetabling example (September-December 2022). The quality engine reports: "
      "99 distinct rooms used; average occupancy of 67.6% of normal capacity; zero room "
      "double-bookings, showing the published timetable is internally consistent in time; "
      "3,343 lessons (12.8%) whose enrolled students exceed the assigned room's normal "
      "capacity; and 5,388 lessons (20.7%) whose requested room characteristics are not "
      "satisfied by the assigned room. These last two findings are precisely the class of "
      "problem the allocation optimiser addresses: for each flagged lesson it proposes "
      "free rooms that satisfy capacity and requested features, ranked by best fit.")

pdf.h1("6. Testing")
pdf.p("Unit tests cover the domain rules: conflict detection (including the adjacent-lessons "
      "boundary case), occupancy computation, feature matching, suggestion ranking with busy "
      "rooms excluded, and aggregate quality metrics. All tests pass "
      "(python -m unittest discover tests). End-to-end smoke tests exercise every route "
      "(dashboard, import, timetables, classrooms, quality, allocation, export, login) "
      "against imported sample data. Testing the domain in isolation was a direct consequence "
      "of the testability scenario in Section 3: because the rules are pure functions, the "
      "most defect-prone logic is verified without any infrastructure.")

pdf.h1("7. Development Process and Project Management")
pdf.p("Development followed an iterative, Scrum-inspired process: a prioritised backlog "
      "(import -> visualisation -> quality -> allocation -> access control -> export), short "
      "increments each ending with a runnable system, and review against the brief's feature "
      "groups. Progress was tracked on a digital board (backlog / in progress / done), and all "
      "artefacts - source code, diagrams, this report - are versioned in the project repository "
      "on GitHub, as required by the brief. Documentation uses UML-style views (use case, class, "
      "component-and-connector, deployment) produced from the code structure, keeping "
      "documentation and implementation consistent (architecturally-evident coding style).")

pdf.h1("8. Individual Submission Note")
pdf.p("I joined the course late this semester, after the project groups had been formed, and "
      "was therefore unable to join a group. I developed this project individually, implementing "
      "the core subset of Project 1 described in Section 2, and I submit it for assessment "
      "under the same criteria. I remain available for the presentation and discussion, and I "
      "thank the teaching team for their understanding.")

pdf.h1("9. Architecture Evaluation and Trade-offs")
pdf.bullets([
    "Layering vs. simplicity: three layers add indirection, but the testability/modifiability scenarios justified it; a single-file script would have failed both.",
    "SQLite vs. client-server DBMS: embedded storage limits concurrent writers, acceptable for a single-coordinator tool and ideal for reproducible assessment; the repository boundary contains the impact of a future change.",
    "Rule-based allocation vs. optimisation solver: best-fit heuristics are explainable and instant; a constraint solver (e.g. CP-SAT) is future work if global optimisation is required.",
    "Server-rendered UI vs. SPA: server rendering keeps the stack minimal and accessible; richer interactivity (drag-and-drop timetables) is recorded as future work.",
])
pdf.p("Against the Section 3 scenarios, the architecture satisfies modifiability (new metrics "
      "are domain-only changes), testability (full rule coverage in unit tests), usability "
      "(conflict-to-solution path in two clicks), performance (full-file import and metrics in "
      "seconds) and interoperability (institutional CSV in/out).")

pdf.h1("10. Conclusions")
pdf.p("The delivered system implements the core of ISCTE timetable management - import, "
      "visualisation, quality assessment and allocation optimisation - on an architecture whose "
      "decisions are traceable to explicit quality-attribute scenarios. The main lesson, "
      "consistent with the course, is that architecture is the set of decisions that are "
      "expensive to change later: layering, the repository boundary and pure domain rules were "
      "chosen precisely because they keep the expensive decisions reversible.")

pdf.h1("References")
pdf.bullets([
    "Bass, L., Clements, P., Kazman, R. Software Architecture in Practice. Addison-Wesley.",
    "Fowler, M. Patterns of Enterprise Application Architecture. Addison-Wesley.",
    "Gamma, E. et al. Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley.",
    "Richards, M., Ford, N. Fundamentals of Software Architecture. O'Reilly.",
    "Richardson, C. Microservices Patterns. Manning.",
    "ADS course materials (FUC, lecture slides 01-08) and Project 1 statement, Moodle 2026/2027.",
])

pdf.output("docs/ADS-Project-Report-Osama-Ali.pdf")
print("report done, pages:", pdf.page_no())
