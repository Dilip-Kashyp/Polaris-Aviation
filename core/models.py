from dataclasses import dataclass


class InputError(ValueError):
    pass


@dataclass(frozen=True)
class Leg:
    id: str
    origin: str
    destination: str
    depart: int
    arrive: int


@dataclass(frozen=True)
class Update:
    name: str
    leg: str
    depart: int
    arrive: int


@dataclass(frozen=True)
class InputData:
    legs: tuple[Leg, ...]
    proposals: dict[str, tuple[str, ...]]
    updates: tuple[Update, ...]


@dataclass(frozen=True)
class LegalDuty:
    id: str
    legs: tuple[str, ...]
    wait_minutes: int
