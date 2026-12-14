from itertools import combinations

from . import constants
from .duty_evaluator import evaluate_duty
from .models import Leg, LegalDuty


def choose_duties(
    timetable: dict[str, Leg], proposals: dict[str, tuple[str, ...]]
) -> tuple[LegalDuty, ...]:
    legal = [
        duty
        for duty_id, duty_legs in proposals.items()
        if (duty := evaluate_duty(duty_id, duty_legs, timetable)) is not None
    ]
    best_score: tuple[int, int, int, tuple[str, ...]] | None = None
    best_candidate: tuple[LegalDuty, ...] = ()
    for size in range(min(constants.MAX_CREWS, len(legal)) + 1):
        for candidate in combinations(legal, size):
            used_legs: set[str] = set()
            overlaps = False
            for duty in candidate:
                if used_legs.intersection(duty.legs):
                    overlaps = True
                    break
                used_legs.update(duty.legs)
            if overlaps:
                continue
            duty_ids = tuple(sorted(duty.id for duty in candidate))
            total_wait = sum(duty.wait_minutes for duty in candidate)
            score = (-len(used_legs), len(candidate), total_wait, duty_ids)
            if best_score is None or score < best_score:
                best_score = score
                best_candidate = candidate
    return best_candidate
