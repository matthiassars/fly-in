from abc import ABC, abstractmethod
from enum import Enum
from itertools import count
from collections import defaultdict
from math import inf

import numpy

from .color import Colors


class Location(ABC):
    """Abstract class for a hub or connection."""

    def __init__(self) -> None:
        self.name: str = ""

    @property
    @abstractmethod
    def color_name(self) -> str:
        return ""


class Zone(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hub(Location):
    """Class for hubs in a map."""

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
        if max_drones < 0:
            raise ValueError(
                f"negative max_drones for hub {name!r}: {max_drones}"
            )
        self.id = next(Hub.id_counter)
        self.name = name
        self.pos = numpy.array([x, y, 0.0])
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
        """Return a colored version of the hub's name."""
        return self.color.str(self.name)


class Connection(Location):
    """Class for connection in a map."""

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
        raise ValueError

    @property
    def color_name(self) -> str:
        """Return a colored version of the hub's name."""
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

    def set_nb_drones(self, nb_drones: int) -> None:
        """Set the number of drones in the map."""
        if nb_drones < 0:
            raise ValueError(
                f"nb_drones must be a positive integer, got '{nb_drones}'"
            )
        self.nb_drones = nb_drones

    def find_hub(self, hub_name: str) -> Hub:
        """Find a hub by its name `hub_name`."""
        try:
            return next((hub for hub in self.hubs if hub.name == hub_name))
        except StopIteration:
            raise ValueError(f"no hub with name {hub_name!r}")

    def add_hub(self, hub: Hub) -> None:
        """Add a hub to the map."""
        if any(old_hub.name == hub.name for old_hub in self.hubs):
            raise ValueError(f"multiple hubs with name {hub.name!r}")
        if any(
            numpy.array_equal(old_hub.pos, hub.pos) for old_hub in self.hubs
        ):
            raise ValueError(
                f"multiple hubs with coordinates {hub.pos[0]:g},{hub.pos[1]:g}"
            )
        self.hubs.append(hub)

    def add_start_hub(self, hub: Hub) -> None:
        """Add a start hub to the map."""
        if hasattr(self, "start_hub"):
            raise ValueError(
                "multiple start_hub definitions: "
                f"{self.start_hub.name!r} and {hub.name!r}"
            )
        self.add_hub(hub)
        self.start_hub = hub
        hub.max_drones = inf

    def add_end_hub(self, hub: Hub) -> None:
        """Add an end hub to the map."""
        if hasattr(self, "end_hub"):
            raise ValueError(
                "multiple end_hub definitions: "
                f"{self.end_hub.name!r} and {hub.name!r}"
            )
        self.add_hub(hub)
        self.end_hub = hub
        hub.max_drones = inf

    def add_connection(
        self, hub_name1: str, hub_name2: str, capacity: int
    ) -> None:
        """Add a connection to the map."""
        if capacity < 0:
            raise ValueError(
                f"negative capacity for connection '{hub_name1}-{hub_name2}':"
                f"{capacity}"
            )
        hub1 = self.find_hub(hub_name1)
        hub2 = self.find_hub(hub_name2)
        if hub1 == hub2:
            raise ValueError(f"connecting the same hub '{hub1.name}'")

        conn = Connection(hub1, hub2, capacity)
        if any(old_conn.hubs == conn.hubs for old_conn in self.connections):
            raise ValueError(f"multiple connections {conn.name!r}")

        self.connections.append(conn)
        self.adjacent[hub1].append(conn)
        self.adjacent[hub2].append(conn)
        self.neighbors[hub1].append(hub2)
        self.neighbors[hub2].append(hub1)

    def get_connection(self, hub1: Hub, hub2: Hub) -> Connection:
        """Find the connection between the hubs `hub1` and `hub2`."""
        return next(
            conn
            for conn in self.connections
            if (hub1, hub2) == conn.hubs or (hub2, hub1) == conn.hubs
        )

    @property
    def min(self) -> numpy.ndarray:
        """Return the top left corner of the map as Numpy array."""
        return numpy.asarray(numpy.min([h.pos for h in self.hubs], axis=0))

    @property
    def max(self) -> numpy.ndarray:
        """Return the bottom right corner of the map as Numpy array."""
        return numpy.asarray(numpy.max([h.pos for h in self.hubs], axis=0))

    @property
    def size(self) -> numpy.ndarray:
        """Return the size of the map as Numpy array."""
        return numpy.asarray(self.max - self.min + 1)

    @property
    def center(self) -> numpy.ndarray:
        """Return the center point of the map as Numpy array."""
        return numpy.asarray((self.max + self.min) / 2)
