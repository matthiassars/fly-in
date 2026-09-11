from dataclasses import dataclass
from enum import Enum
from typing import Optional
from itertools import count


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


class Hub:
    _id_counter = count()

    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone: Zone,
        color: list[str],
        max_drones: int,
    ) -> None:
        self.id = next(Hub._id_counter)
        self.name = name
        self.x = x
        self.y = y
        self.zone = zone
        self.color = color
        self.max_drones = max_drones
        self.connections: list[Connection] = []


@dataclass(frozen=True)
class Connection:
    hub: Hub
    capacity: int


class Map:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub_idx: int = 0
        self.end_hub_idx: int = 0
        self.hubs: list[Hub] = []

    def find_hub(self, hub_name: str) -> Hub:
        try:
            return next((hub for hub in self.hubs if hub.name == hub_name))
        except StopIteration:
            raise ValueError(f"No hub with name {hub_name!r}")

    def add_connection(
        self, hub_name1: str, hub_name2: str, capacity: int
    ) -> None:
        hub1 = self.find_hub(hub_name1)
        hub2 = self.find_hub(hub_name2)
        self.hubs[hub1.id].connections.append(Connection(hub2, capacity))
        self.hubs[hub2.id].connections.append(Connection(hub1, capacity))
