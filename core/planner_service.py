from typing import Any

from . import constants
from .models import InputData, Leg
from .optimizer import choose_duties
from .plan_validator import validate_plan


def _build_plan(snapshot: str, timetable: dict[str, Leg], proposals: dict[str, tuple[str, ...]]) -> dict[str, Any]:
    selected_duties = choose_duties(timetable, proposals)
    selected = sorted(duty.id for duty in selected_duties)
    covered = {leg_id for duty in selected_duties for leg_id in duty.legs}
    uncovered = [leg.id for leg in timetable.values() if leg.id not in covered]
    return {
        "snapshot": snapshot,
        "selected": selected,
        "uncovered": uncovered,
        "status": constants.COMPLETE_STATUS if not uncovered else constants.PARTIAL_STATUS,
    }


def create_plans(data: InputData) -> list[dict[str, Any]]:
    timetable = {leg.id: leg for leg in data.legs}
    plans: list[dict[str, Any]] = []
    snapshots = [(constants.BASE_SNAPSHOT_NAME, None), *((update.name, update) for update in data.updates)]
    for snapshot, update in snapshots:
        if update is not None:
            current = timetable[update.leg]
            timetable[update.leg] = Leg(
                current.id, current.origin, current.destination, update.depart, update.arrive
            )
        plan = _build_plan(snapshot, timetable, data.proposals)
        valid, errors = validate_plan(plan, snapshot, timetable, data.proposals)
        if not valid:
            raise RuntimeError(f"planner generated an invalid plan: {'; '.join(errors)}")
        plans.append(plan)
    return plans
