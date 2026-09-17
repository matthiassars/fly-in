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
        self.nb_drones: int
        self.start_hub: Hub
        self.end_hub: Hub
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

    @property
    def min_x(self) -> int:
        return min(h.x for h in self.hubs)

    @property
    def max_x(self) -> int:
        return max(h.x for h in self.hubs)

    @property
    def min_y(self) -> int:
        return min(h.y for h in self.hubs)

    @property
    def max_y(self) -> int:
        return max(h.y for h in self.hubs)

    @property
    def width(self) -> int:
        return self.max_x - self.min_x + 1

    @property
    def height(self) -> int:
        return self.max_y - self.min_y + 1

    @property
    def center_x(self) -> float:
        return (self.max_x + self.min_x) / 2

    @property
    def center_y(self) -> float:
        return (self.max_y + self.min_y) / 2
