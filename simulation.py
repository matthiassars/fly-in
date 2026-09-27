from typing import Dict, List
from copy import deepcopy
from functools import singledispatchmethod

from map import Zone, Hub, Connection, Location, Map


class State(Dict[int, Location]):
    def nb_drones(self, loc: Location) -> int:
        return sum(self[drone_id] == loc for drone_id in self)


class Moves(List[State]):
    def print_moves(self) -> None:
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
        while tick >= len(self.states):
            self.states.append(deepcopy(self.states[-1]))
        return self.states[tick]

    def on_connection(
        self, conn: Connection, drone_id: int, tick: int
    ) -> bool:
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
    def nb_drones(self, loc, tick: int) -> int:
        raise NotImplementedError

    @nb_drones.register
    def _(self, hub: Hub, tick: int) -> int:
        if not 0 <= tick < len(self.states):
            return 0
        return self.states[tick].nb_drones(hub)

    @nb_drones.register
    def _(self, conn: Connection, tick: int) -> int:
        if not 0 < tick < len(self.states):
            return 0
        # print(
        #     f"      {tick} {conn.color_name}:",
        #     "  ".join(
        #         f"{drone_id} {self.on_connection(conn, drone_id, tick)}"
        #         for drone_id in self.states[tick]
        #     ),
        # )
        return sum(
            self.on_connection(conn, drone_id, tick)
            for drone_id in self.states[tick]
        )

    def is_available(self, hub: Hub, neighbor: Hub, tick: int) -> bool:
        conn = self.map.get_connection(hub, neighbor)
        if neighbor.zone == Zone.RESTRICTED:
            return (
                self.nb_drones(conn, tick) < conn.capacity
                and self.nb_drones(conn, tick + 1) < conn.capacity
                and self.nb_drones(neighbor, tick + 1) < neighbor.max_drones
                and self.nb_drones(neighbor, tick + 2) < neighbor.max_drones
            )
        return (
            self.nb_drones(conn, tick + 1) < conn.capacity
            and self.nb_drones(neighbor, tick + 1) < neighbor.max_drones
        )

    def get_distances(self) -> dict[Hub, int]:
        distances: dict[Hub, int] = {hub: -1 for hub in self.map.hubs}
        distances[self.map.end_hub] = 0
        tick: int = 0
        while distances[self.map.start_hub] == -1:
            # print("tick:", tick)
            # print(
            #     ", ".join(
            #         f"{hub.name} {distances[hub]}" for hub in self.map.hubs
            #     )
            # )
            state = self.get_state(tick + 1)
            # print(
            #     "state:",
            #     ", ".join(
            #         f"drone {drone_id}: {state[drone_id].name}"
            #         for drone_id in state
            #     ),
            # )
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
            tick += 1
        return distances

    def add_drone(self, drone_id: int) -> None:
        distances: dict[Hub, int] = self.get_distances()
        # print(
        #     f"drone {drone_id}  distances:\n" +
        #     "\n".join(
        #         f"    {hub.color_name} {distances[hub]}" for hub in self.map.hubs
        #     ),
        # )

        loc: Location = self.map.start_hub
        for tick in reversed(range(len(self.states))):
            self.states[tick][drone_id] = loc
            # print(f"    drone: {drone_id}  tick: {tick}  hub: {hub.name}")
            # print(
            #     "        neighbors:",
            #     ", ".join(f"{n.name} ({distances[n]})" for n in neighbors),
            # )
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
            else:
                prev_hub: Hub = self.states[tick + 1][drone_id]
                loc = loc.other(prev_hub)
                self.visited[loc] += 1

        # print("states:")
        # for tick in range(len(self.states)):
        #     print(
        #         f"    {tick}:",
        #         "  ".join(
        #             f"{id}: {self.states[tick][id].name}"
        #             for id in self.states[tick]
        #         ),
        #     )

    def plan_moves(self) -> None:
        for drone_id in reversed(range(self.map.nb_drones)):
            self.add_drone(drone_id)
        self.states.reverse()
        # print("states:")
        # for tick in range(len(self.states)):
        #     print(
        #         f"    {tick}:",
        #         "  ".join(
        #             f"{id}: {self.states[tick][id].name}"
        #             for id in range(len(self.states[tick]))
        #         ),
        #     )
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
