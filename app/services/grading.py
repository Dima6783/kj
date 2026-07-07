from app.models.grading import Grade

PASSING_THRESHOLD = 60.0


def weighted_average(grades: list[Grade]) -> float:
    if not grades:
        return 0.0
    total_weight = sum(g.weight for g in grades)
    if total_weight == 0:
        return 0.0
    return round(sum(g.score * g.weight for g in grades) / total_weight, 2)


def compute_status(average: float) -> str:
    return "pass" if average >= PASSING_THRESHOLD else "fail"
