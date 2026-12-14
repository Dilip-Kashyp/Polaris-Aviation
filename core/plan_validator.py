from typing import Any

from . import constants
from .models import Leg


def validate_plan(
    plan: Any,
    expected_snapshot: str,
    timetable: dict[str, Leg],
    proposals: dict[str, tuple[str, ...]],
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(plan, dict):
        return False, ["plan must be an object"]
    if plan.get("snapshot") != expected_snapshot:
        errors.append("snapshot label does not match")
    selected = plan.get("selected")
    uncovered = plan.get("uncovered")
    if not isinstance(selected, list) or any(not isinstance(value, str) for value in selected):
        return False, errors + ["selected must be an array of duty IDs"]
    if not isinstance(uncovered, list) or any(not isinstance(value, str) for value in uncovered):
        return False, errors + ["uncovered must be an array of leg IDs"]
    if len(selected) > constants.MAX_CREWS:
        errors.append("selected duty count exceeds crew limit")
    if len(selected) != len(set(selected)):
        errors.append("selected contains duplicate duty IDs")
    if len(uncovered) != len(set(uncovered)):
        errors.append("uncovered contains duplicate leg IDs")

    assigned: set[str] = set()
    for duty_id in selected:
        duty_legs = proposals.get(duty_id)
        if duty_legs is None:
            errors.append(f"unknown duty ID {duty_id!r}")
            continue
        if not constants.MIN_LEGS_PER_DUTY <= len(duty_legs) <= constants.MAX_LEGS_PER_DUTY:
            errors.append(f"duty {duty_id!r} has an invalid number of legs")
            continue
        missing_legs = [leg_id for leg_id in duty_legs if leg_id not in timetable]
        if missing_legs:
            errors.append(f"duty {duty_id!r} refers to a missing timetable leg")
            continue
        legs = [timetable[leg_id] for leg_id in duty_legs]
        for previous, following in zip(legs, legs[1:]):
            if following.origin != previous.destination:
                errors.append(f"duty {duty_id!r} has a station mismatch")
                break
            if following.depart - previous.arrive < constants.MIN_CONNECTION_MINUTES:
                errors.append(f"duty {duty_id!r} has an insufficient connection")
                break
        if legs[-1].arrive - legs[0].depart > constants.MAX_DUTY_SPAN_MINUTES:
            errors.append(f"duty {duty_id!r} exceeds the maximum span")
        if len(set(duty_legs)) != len(duty_legs):
            errors.append(f"duty {duty_id!r} contains duplicate legs")
        for leg_id in duty_legs:
            if leg_id in assigned:
                errors.append(f"leg {leg_id!r} is assigned more than once")
            assigned.add(leg_id)

    expected_uncovered = set(timetable) - assigned
    if set(uncovered) != expected_uncovered:
        errors.append("uncovered list does not match omitted timetable legs")
    expected_status = constants.COMPLETE_STATUS if not expected_uncovered else constants.PARTIAL_STATUS
    if plan.get("status") != expected_status:
        errors.append("status does not match coverage")
    return not errors, errors
