"""Domain layer: core entities and pure business rules (no I/O, no framework)."""
from dataclasses import dataclass, field


@dataclass
class Classroom:
    building: str
    name: str
    normal_capacity: int
    exam_capacity: int
    features: list = field(default_factory=list)


@dataclass
class Lesson:
    course: str
    unit: str
    shift: str
    class_group: str
    enrolled: int
    weekday: str
    start: str  # "HH:MM"
    end: str    # "HH:MM"
    date: str
    requested_features: str
    room: str
    capacity: int
    actual_features: str


def _to_minutes(t: str) -> int:
    try:
        h, m = t.strip().split(":")[:2]
        return int(h) * 60 + int(m)
    except Exception:
        return -1


def overlaps(a: Lesson, b: Lesson) -> bool:
    """Two lessons overlap if same date (or same weekday when no date) and time ranges intersect."""
    if a.date and b.date:
        if a.date != b.date:
            return False
    elif a.weekday != b.weekday:
        return False
    return _to_minutes(a.start) < _to_minutes(b.end) and _to_minutes(b.start) < _to_minutes(a.end)


def find_room_conflicts(lessons):
    """Return list of (lesson_a, lesson_b) pairs double-booked in the same room."""
    conflicts = []
    by_room = {}
    for les in lessons:
        if les.room:
            by_room.setdefault(les.room, []).append(les)
    for room, items in by_room.items():
        items.sort(key=lambda l: (l.date, l.start))
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if overlaps(items[i], items[j]):
                    conflicts.append((items[i], items[j]))
    return conflicts


def occupancy_rate(lesson: Lesson, room: Classroom | None) -> float:
    cap = room.normal_capacity if room else lesson.capacity
    if not cap:
        return 0.0
    return round(100.0 * lesson.enrolled / cap, 1)


def feature_match(requested: str, room: Classroom | None) -> bool:
    if not requested or requested.strip() in ("", "-"):
        return True
    if room is None:
        return False
    req = requested.strip().lower()
    return any(req in f.lower() or f.lower() in req for f in room.features)


def quality_metrics(lessons, rooms_by_name):
    """Aggregate timetable quality indicators (Feature group 3)."""
    total = len(lessons)
    conflicts = find_room_conflicts(lessons)
    over_capacity = []
    feature_misses = []
    occupancies = []
    for les in lessons:
        room = rooms_by_name.get(les.room)
        rate = occupancy_rate(les, room)
        occupancies.append(rate)
        if rate > 100:
            over_capacity.append(les)
        if not feature_match(les.requested_features, room):
            feature_misses.append(les)
    avg_occ = round(sum(occupancies) / len(occupancies), 1) if occupancies else 0.0
    rooms_used = len({l.room for l in lessons if l.room})
    return {
        "total_lessons": total,
        "rooms_used": rooms_used,
        "room_conflicts": len(conflicts),
        "conflict_pairs": conflicts[:50],
        "over_capacity": over_capacity[:50],
        "over_capacity_count": len(over_capacity),
        "feature_misses": feature_misses[:50],
        "feature_miss_count": len(feature_misses),
        "average_occupancy": avg_occ,
    }


def suggest_rooms(lesson: Lesson, rooms, lessons, limit=5):
    """Classroom allocation suggestions (Feature group 4):
    rooms that fit capacity + requested feature and are free at the lesson time,
    ranked by best fit (smallest sufficient capacity first)."""
    busy = set()
    for other in lessons:
        if other is not lesson and other.room and overlaps(lesson, other):
            busy.add(other.room)
    candidates = []
    for room in rooms:
        if room.name in busy:
            continue
        if room.normal_capacity < lesson.enrolled:
            continue
        if not feature_match(lesson.requested_features, room):
            continue
        candidates.append(room)
    candidates.sort(key=lambda r: (r.normal_capacity - lesson.enrolled, r.name))
    return candidates[:limit]
