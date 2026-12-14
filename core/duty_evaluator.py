from . import constants
from .models import Leg, LegalDuty


def evaluate_duty(
    duty_id: str, leg_ids: tuple[str, ...], timetable: dict[str, Leg]
) -> LegalDuty | None:
    sequence = [timetable[leg_id] for leg_id in leg_ids]
    wait_minutes = 0
    for previous, following in zip(sequence, sequence[1:]):
        connection = following.depart - previous.arrive
        if previous.destination != following.origin or connection < constants.MIN_CONNECTION_MINUTES:
            return None
        wait_minutes += connection
    if sequence[-1].arrive - sequence[0].depart > constants.MAX_DUTY_SPAN_MINUTES:
        return None
    return LegalDuty(duty_id, leg_ids, wait_minutes)
