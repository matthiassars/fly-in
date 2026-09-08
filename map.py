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
class Connection:
    hub_idx: int
    capacity: int


class Hub:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone: Zone,
        color: list[str],
        max_drones: int,
    ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.zone = zone
        self.color = color
        self.max_drones = max_drones
        self.connections: list[Connection] = []


class Map:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub_idx: int = 0
        self.end_hub_idx: int = 0
        self.hubs: list[Hub] = []

    def get_hub_idx(self, hub_name) -> int:
        try:
            return next(
            i for i, hub in enumerate(self.hubs) if hub.name == hub_name
        )
        except Exception as e:
            raise Exception()

    def add_connection(
        self, hub_name1: str, hub_name2: str, capacity: int
    ) -> None:
        idx1 = self.get_hub_idx(hub_name1)
        idx2 = self.get_hub_idx(hub_name2)
        self.hubs[idx1].connections.append(Connection(idx2, capacity))
        self.hubs[idx2].connections.append(Connection(idx1, capacity))
