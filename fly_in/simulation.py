from typing import Dict, List
from copy import deepcopy
from functools import singledispatchmethod

from .map import Zone, Hub, Connection, Location, Map


class State(Dict[int, Location]):
    """Class for the state of the system as a dictionary: keys are the drone
    ids, values are the hubs / connections."""

    def nb_drones(self, loc: Location) -> int:
        """Return the number of drones on a hub or connection."""
        return sum(self[drone_id] == loc for drone_id in self)


class Moves(List[State]):
    """Class for the sequence of states or moves."""

    def print_moves(self) -> None:
        """Print the moves to the terminal."""
        for moves in self:
            print(
                " ".join(
                    [
                        f"D{drone_id + 1}-{moves[drone_id].color_name}"
                        for drone_id in moves
                    ]
                )
            )


class Simulation:
    def __init__(self, map: Map) -> None:
        self.map = map
        self.states = Moves([State()])
        self.moves = Moves([])
        self.visited: dict[Hub, int] = {hub: 0 for hub in map.hubs}
        self.plan_moves()

    def get_state(self, tick: int) -> State:
        """Return a state on a given point in time. Append states if
        nessecary."""
        while tick >= len(self.states):
            self.states.append(deepcopy(self.states[-1]))
        return self.states[tick]

    def on_connection(
        self, conn: Connection, drone_id: int, tick: int
    ) -> bool:
        """Return True iff drone `drone_id` is on the hub or connection."""
        if self.states[tick][drone_id] == conn:
            return True
        if not 0 < tick < len(self.states):
            return False
        return (
            self.states[tick - 1][drone_id] == conn.hubs[0]
            and self.states[tick][drone_id] == conn.hubs[1]
        ) or (
            self.states[tick - 1][drone_id] == conn.hubs[1]
            and self.states[tick][drone_id] == conn.hubs[0]
        )

    @singledispatchmethod
    def nb_drones(self, loc: Location, tick: int) -> int:
        """Base method to return the number of drones on a hub o connection."""
        raise NotImplementedError

    @nb_drones.register
    def _(self, hub: Hub, tick: int) -> int:
        """Return the number of drones on a hub."""
        if not 0 <= tick < len(self.states):
            return 0
        return self.states[tick].nb_drones(hub)

    @nb_drones.register
    def _(self, conn: Connection, tick: int) -> int:
        """Return the number of drones on a connection."""
        if not 0 < tick < len(self.states):
            return 0
        return sum(
            self.on_connection(conn, drone_id, tick)
            for drone_id in self.states[tick]
        )

    def is_available(self, hub: Hub, neighbor: Hub, tick: int) -> bool:
        """Return True iff the hub `neighbor` is available from hub `hub`."""
        conn = self.map.get_connection(hub, neighbor)
        if neighbor.zone == Zone.RESTRICTED:
            return (
                self.nb_drones(conn, tick + 1) < conn.capacity
                and self.nb_drones(neighbor, tick + 2) < neighbor.max_drones
            )
        return (
            self.nb_drones(conn, tick + 1) < conn.capacity
            and self.nb_drones(neighbor, tick + 1) < neighbor.max_drones
        )

    def get_distances(self) -> dict[Hub, int]:
        """Return a dictionary of distances wrt to the end hub using Dijkstra's
        algorithm.

        Initial value is -1, and the distance hubs not part of the shortest
        path may be left to -1."""
        distances: dict[Hub, int] = {hub: -1 for hub in self.map.hubs}
        distances[self.map.end_hub] = 0
        tick: int = 0
        for _ in range(2 * self.map.nb_drones * len(self.map.hubs)):
            self.get_state(tick + 1)
            for hub in [
                hub for hub in self.map.hubs if 0 <= distances[hub] <= tick
            ]:
                for neighbor in self.map.neighbors[hub]:
                    if distances[neighbor] == -1 and self.is_available(
                        hub, neighbor, tick
                    ):
                        distances[neighbor] = tick + (
                            2 if neighbor.zone == Zone.RESTRICTED else 1
                        )
            if distances[self.map.start_hub] != -1:
                return distances
            tick += 1
        raise Exception("No solution found")

    def add_drone(self, drone_id: int) -> None:
        """Add a drone to the system."""
        distances: dict[Hub, int] = self.get_distances()

        loc: Location = self.map.start_hub
        for tick in reversed(range(len(self.states))):
            self.states[tick][drone_id] = loc
            if isinstance(loc, Hub):
                next_hubs: list[Hub] = [
                    neighbor
                    for neighbor in self.map.neighbors[loc]
                    if 0 <= distances[neighbor] < distances[loc]
                ]
                if next_hubs:
                    next_hubs.sort(
                        key=lambda hub: (
                            hub.zone != Zone.PRIORITY,
                            self.visited[hub],
                        )
                    )
                    if next_hubs[0].zone == Zone.RESTRICTED:
                        loc = next(
                            conn
                            for conn in self.map.adjacent[loc]
                            if conn.other(loc) == next_hubs[0]
                        )
                    else:
                        loc = next_hubs[0]
                        self.visited[loc] += 1
            elif isinstance(loc, Connection):
                prev_hub = self.states[tick + 1][drone_id]
                if isinstance(prev_hub, Hub):
                    loc = loc.other(prev_hub)
                    self.visited[loc] += 1
                else:
                    raise Exception
            else:
                raise Exception

    def plan_moves(self) -> None:
        """Plan the moves, starting from the last drone."""
        for drone_id in reversed(range(self.map.nb_drones)):
            self.add_drone(drone_id)
        self.states.reverse()
        for tick in range(1, len(self.states)):
            self.moves.append(
                State(
                    {
                        drone_id: loc
                        for drone_id, loc in self.states[tick].items()
                        if self.states[tick - 1][drone_id]
                        != self.states[tick][drone_id]
                    }
                )
            )
