from typing import Any

from . import constants
from .models import InputData, InputError, Leg, Update


def _require_object(value: Any, location: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InputError(f"{location} must be an object")
    return value


def _require_string(value: Any, location: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{location} must be a non-empty string")
    return value


def _require_integer(value: Any, location: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{location} must be an integer")
    if not constants.DAY_START_MINUTE <= value <= constants.DAY_END_MINUTE:
        raise InputError(
            f"{location} must be between {constants.DAY_START_MINUTE} "
            f"and {constants.DAY_END_MINUTE} minutes"
        )
    return value


def _validate_times(depart: int, arrive: int, location: str) -> None:
    if depart >= arrive:
        raise InputError(f"{location}: depart must be earlier than arrive")


def parse_input(raw: Any) -> InputData:
    root = _require_object(raw, "input")
    missing = {"legs", "proposals", "updates"} - root.keys()
    if missing:
        raise InputError(f"input is missing required field(s): {', '.join(sorted(missing))}")
    if not isinstance(root["legs"], list):
        raise InputError("legs must be an array")

    legs: list[Leg] = []
    leg_ids: set[str] = set()
    for index, item in enumerate(root["legs"]):
        location = f"legs[{index}]"
        item = _require_object(item, location)
        try:
            leg_id = _require_string(item["id"], f"{location}.id")
            origin = _require_string(item["origin"], f"{location}.origin")
            destination = _require_string(item["destination"], f"{location}.destination")
            depart = _require_integer(item["depart"], f"{location}.depart")
            arrive = _require_integer(item["arrive"], f"{location}.arrive")
        except KeyError as error:
            raise InputError(f"{location} is missing required field {error.args[0]!r}") from None
        if leg_id in leg_ids:
            raise InputError(f"duplicate leg ID: {leg_id}")
        _validate_times(depart, arrive, location)
        leg_ids.add(leg_id)
        legs.append(Leg(leg_id, origin, destination, depart, arrive))

    proposal_map = _require_object(root["proposals"], "proposals")
    proposals: dict[str, tuple[str, ...]] = {}
    for duty_id, duty_legs in proposal_map.items():
        duty_id = _require_string(duty_id, "proposal duty ID")
        if not isinstance(duty_legs, list):
            raise InputError(f"proposal {duty_id!r} must contain an array of leg IDs")
        if not constants.MIN_LEGS_PER_DUTY <= len(duty_legs) <= constants.MAX_LEGS_PER_DUTY:
            raise InputError(
                f"proposal {duty_id!r} must contain between "
                f"{constants.MIN_LEGS_PER_DUTY} and {constants.MAX_LEGS_PER_DUTY} legs"
            )
        normalized = tuple(
            _require_string(leg_id, f"proposal {duty_id!r} leg ID") for leg_id in duty_legs
        )
        if len(set(normalized)) != len(normalized):
            raise InputError(f"proposal {duty_id!r} contains a duplicate leg ID")
        unknown = set(normalized) - leg_ids
        if unknown:
            raise InputError(f"proposal {duty_id!r} refers to unknown leg(s): {', '.join(sorted(unknown))}")
        proposals[duty_id] = normalized

    if not isinstance(root["updates"], list):
        raise InputError("updates must be an array")
    updates: list[Update] = []
    update_names: set[str] = {constants.BASE_SNAPSHOT_NAME}
    for index, item in enumerate(root["updates"]):
        location = f"updates[{index}]"
        item = _require_object(item, location)
        try:
            name = _require_string(item["name"], f"{location}.name")
            leg_id = _require_string(item["leg"], f"{location}.leg")
            depart = _require_integer(item["depart"], f"{location}.depart")
            arrive = _require_integer(item["arrive"], f"{location}.arrive")
        except KeyError as error:
            raise InputError(f"{location} is missing required field {error.args[0]!r}") from None
        if name in update_names:
            raise InputError(f"duplicate or reserved update name: {name}")
        if leg_id not in leg_ids:
            raise InputError(f"{location} refers to unknown leg {leg_id!r}")
        _validate_times(depart, arrive, location)
        update_names.add(name)
        updates.append(Update(name, leg_id, depart, arrive))

    return InputData(tuple(legs), proposals, tuple(updates))
