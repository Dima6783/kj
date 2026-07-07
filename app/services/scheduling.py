"""Simple greedy timetable suggestion.

Given a list of courses (each with a teacher and a weekly hour count) and a
list of available day/slot combinations, suggest a non-conflicting schedule.
This is intentionally simple (greedy, no backtracking) -- good enough as a
starting assistant for a human scheduler, not a full constraint solver.
"""

DAYS = ["mon", "tue", "wed", "thu", "fri"]
SLOTS_PER_DAY = 7


def suggest_schedule(courses: list[dict]) -> dict:
    """
    courses: [{"course_id": int, "teacher_id": int, "hours_per_week": int}, ...]
    returns: {"assignments": [{"course_id", "day", "slot"}], "unplaced": [course_id, ...]}
    """
    teacher_busy: dict[int, set[tuple[str, int]]] = {}
    class_busy: set[tuple[str, int]] = set()
    assignments = []
    unplaced = []

    for c in courses:
        placed_hours = 0
        teacher_id = c["teacher_id"]
        teacher_busy.setdefault(teacher_id, set())

        for day in DAYS:
            for slot in range(1, SLOTS_PER_DAY + 1):
                if placed_hours >= c["hours_per_week"]:
                    break
                key = (day, slot)
                if key in teacher_busy[teacher_id] or key in class_busy:
                    continue
                teacher_busy[teacher_id].add(key)
                class_busy.add(key)
                assignments.append({"course_id": c["course_id"], "day": day, "slot": slot})
                placed_hours += 1
            if placed_hours >= c["hours_per_week"]:
                break

        if placed_hours < c["hours_per_week"]:
            unplaced.append(c["course_id"])

    return {"assignments": assignments, "unplaced": unplaced}
