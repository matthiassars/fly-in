from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Zone(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    @property
    def movement_cost(self) -> Optional[int]:
        return {
            Zone.NORMAL: 1,
            Zone.PRIORITY: 1,
            Zone.RESTRICTED: 2,
            Zone.BLOCKED: None,
        }[self]


@dataclass(frozen=True)
class Hub:
    x: int
    y: int
    zone: Zone
    color: list[str]
    max_drones: int


@dataclass(frozen=True)
class Connection:
    hubs: tuple[str, str]
    capacity: int

    def other(self, name: str) -> str:
        a, b = self.hubs
        return b if name == a else a


class Map:
    def __init__(self) -> None:
        self.nb_drones: int
        self.start_hub: str
        self.end_hub: str
        self.hubs: dict[str, Hub] = {}
        self.connections: set[Connection] = set()
