"""Unit tests for the domain rules. Run: python -m pytest tests/  (or unittest)."""
import unittest

from app.domain import (Classroom, Lesson, feature_match, find_room_conflicts,
                        occupancy_rate, quality_metrics, suggest_rooms)


def lesson(room="A1", start="09:00", end="11:00", date="2026-09-14",
           enrolled=30, requested=""):
    return Lesson("MEI", "ADS", "T1", "A", enrolled, "Monday", start, end,
                  date, requested, room, 40, "")


class TestDomain(unittest.TestCase):
    def test_conflict_detected(self):
        a, b = lesson(), lesson(start="10:00", end="12:00")
        self.assertEqual(len(find_room_conflicts([a, b])), 1)

    def test_no_conflict_when_adjacent(self):
        a, b = lesson(), lesson(start="11:00", end="13:00")
        self.assertEqual(find_room_conflicts([a, b]), [])

    def test_occupancy(self):
        room = Classroom("B1", "A1", 40, 30, [])
        self.assertEqual(occupancy_rate(lesson(enrolled=20), room), 50.0)

    def test_feature_match(self):
        room = Classroom("B1", "Lab1", 30, 20, ["Lab Informática"])
        self.assertTrue(feature_match("Lab Informática", room))
        self.assertFalse(feature_match("Anfiteatro aulas", room))

    def test_suggestions_fit_and_free(self):
        rooms = [Classroom("B1", "Small", 10, 8, []),
                 Classroom("B1", "Big", 80, 60, []),
                 Classroom("B1", "Busy", 80, 60, [])]
        les = lesson(enrolled=50)
        other = lesson(room="Busy")
        sugg = suggest_rooms(les, rooms, [les, other])
        self.assertEqual([r.name for r in sugg], ["Big"])

    def test_quality_metrics(self):
        rooms = {"A1": Classroom("B1", "A1", 40, 30, [])}
        m = quality_metrics([lesson(enrolled=50)], rooms)
        self.assertEqual(m["over_capacity_count"], 1)


if __name__ == "__main__":
    unittest.main()
