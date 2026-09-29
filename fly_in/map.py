from enum import Enum
from abc import ABC
from itertools import count
from collections import defaultdict
from math import inf

from .color import Colors


class Location(ABC):
    def __init__(self) -> None:
        self.name: str = ""

    @property
    def color_name(self) -> str:
        return ""


class Zone(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hub(Location):
    id_counter = count()

    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone: Zone,
        color: Colors,
        max_drones: int | float,
    ) -> None:
        self.id = next(Hub.id_counter)
        self.name = name
        self.x = x
        self.y = y
        self.zone = zone
        self.color = color
        self.max_drones = 0 if zone == Zone.BLOCKED else max_drones

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Hub):
            return NotImplemented
        return self.id == other.id

    def __lt__(self, other: "Hub") -> bool:
        return self.id < other.id

    def __hash__(self) -> int:
        return hash(self.id)

    @property
    def color_name(self) -> str:
        return self.color.str(self.name)


class Connection(Location):
    def __init__(self, hub1: Hub, hub2: Hub, capacity: int = 1) -> None:
        self.hubs: tuple[Hub, Hub] = (
            (hub1, hub2) if hub1 < hub2 else (hub2, hub1)
        )
        self.capacity: int = capacity
        self.name = f"{hub1.name}-{hub2.name}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Connection):
            return NotImplemented
        return self.hubs == other.hubs

    def __hash__(self) -> int:
        return hash(self.hubs)

    def other(self, hub: Hub) -> Hub:
        if hub == self.hubs[0]:
            return self.hubs[1]
        elif hub == self.hubs[1]:
            return self.hubs[0]
        raise Exception

    @property
    def color_name(self) -> str:
        return f"{self.hubs[0].color_name}-{self.hubs[1].color_name}"


class Map:
    def __init__(self) -> None:
        self.nb_drones: int
        self.start_hub: Hub
        self.end_hub: Hub
        self.hubs: list[Hub] = []
        self.connections: list[Connection] = []
        self.adjacent: defaultdict[Hub, list[Connection]] = defaultdict(list)
        self.neighbors: defaultdict[Hub, list[Hub]] = defaultdict(list)

    def find_hub(self, hub_name: str) -> Hub:
        try:
            return next((hub for hub in self.hubs if hub.name == hub_name))
        except StopIteration:
            raise ValueError(f"no hub with name {hub_name!r}")

    def add_hub(self, hub: Hub) -> None:
        if any(old_hub.name == hub.name for old_hub in self.hubs):
            raise ValueError(f"multiple hubs with name {hub.name!r}")
        self.hubs.append(hub)

    def add_start_hub(self, hub: Hub) -> None:
        if hasattr(self, "start_hub"):
            raise ValueError(
                "multiple start_hub definitions: "
                f"{self.start_hub.name!r} and {hub.name!r}"
            )
        self.hubs.append(hub)
        self.start_hub = hub
        hub.max_drones = inf

    def add_end_hub(self, hub: Hub) -> None:
        if hasattr(self, "end_hub"):
            raise ValueError(
                "multiple end_hub definitions: "
                f"{self.end_hub.name!r} and {hub.name!r}"
            )
        self.hubs.append(hub)
        self.end_hub = hub
        hub.max_drones = inf

    def add_connection(
        self, hub_name1: str, hub_name2: str, capacity: int
    ) -> None:
        hub1 = self.find_hub(hub_name1)
        hub2 = self.find_hub(hub_name2)
        conn = Connection(hub1, hub2, capacity)
        self.connections.append(conn)
        self.adjacent[hub1].append(conn)
        self.adjacent[hub2].append(conn)
        self.neighbors[hub1].append(hub2)
        self.neighbors[hub2].append(hub1)

    def get_connection(self, hub1: Hub, hub2: Hub) -> Connection:
        return next(
            conn
            for conn in self.connections
            if (hub1, hub2) == conn.hubs or (hub2, hub1) == conn.hubs
        )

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
