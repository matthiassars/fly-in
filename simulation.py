from typing import Dict
from copy import deepcopy

from map import Zone, Hub, Map


class Moves(Dict[int, Hub]):
    def nb_drones(self, hub: Hub) -> int:
        return sum(val == hub for val in self.values())


class Simulation:
    def __init__(self, map: Map) -> None:
        self.map = map
        self.states: list[Moves] = [Moves()]
        self.moves: list[Moves] = []
        self.plan_moves()

    def print_moves(self) -> None:
        for moves in self.moves:
            print(
                " ".join(
                    [
                        f"D{drone_id + 1}-{moves[drone_id].name}"
                        for drone_id in moves
                    ]
                )
            )

    def get_state(self, tick: int) -> Moves:
        while tick >= len(self.states):
            self.states.append(deepcopy(self.states[-1]))
        return self.states[tick]

    def get_distances(self) -> dict[Hub, int]:
        distances: dict[Hub, int] = {hub: -1 for hub in self.map.hubs}
        distances[self.map.end_hub] = 0
        tick: int = 0
        while distances[self.map.start_hub] == -1:
            print("tick:", tick)
            print(
                ", ".join(
                    f"{hub.name} {distances[hub]}" for hub in self.map.hubs
                )
            )

            state = self.get_state(tick + 1)
            print(
                "state:",
                ", ".join(
                    f"drone {drone_id}: {state[drone_id].name}"
                    for drone_id in state
                ),
            )
            for hub in [
                hub for hub in self.map.hubs if 0 <= distances[hub] <= tick
            ]:
                for conn in self.map.adjacent[hub]:
                    neighbor = conn.other(hub)
                    if (
                        distances[neighbor] == -1
                        and state.nb_drones(neighbor) < neighbor.max_drones
                    ):
                        distances[neighbor] = (
                            tick + neighbor.zone.movement_cost
                        )
            tick += 1
        return distances

    def add_drone(self, drone_id: int) -> None:
        print("drone", drone_id)
        distances: dict[Hub, int] = self.get_distances()
        print(
            "distances:",
            ", ".join(f"{hub.name} {distances[hub]}" for hub in self.map.hubs),
        )

        hub: Hub = self.map.start_hub
        for tick in reversed(range(len(self.states))):
            self.states[tick][drone_id] = hub
            print(f"    drone: {drone_id}  tick: {tick}  hub: {hub.name}")
            if (
                hub.zone == Zone.RESTRICTED
                and self.states[tick + 1][drone_id] != hub
            ):
                # print("        waiting!")
                continue
            neighbors = [c.other(hub) for c in self.map.adjacent[hub]]
            # print(
            #     "        neighbors:",
            #     ", ".join(f"{n.name} ({distances[n]})" for n in neighbors),
            # )
            next_hubs = [
                neighbor
                for neighbor in neighbors
                if 0 <= distances[neighbor] < distances[hub]
            ]
            if next_hubs:
                hub = next_hubs[0]
        print("states:")
        for tick in range(len(self.states)):
            print(
                f"    {tick}:",
                "  ".join(
                    f"{id}: {self.states[tick][id].name}"
                    for id in self.states[tick]
                ),
            )

    def plan_moves(self) -> None:
        for drone_id in reversed(range(self.map.nb_drones)):
            self.add_drone(drone_id)
        self.states.reverse()
        print("states:")
        for tick in range(len(self.states)):
            print(
                f"    {tick}:",
                "  ".join(
                    f"{id}: {self.states[tick][id].name}"
                    for id in range(len(self.states[tick]))
                ),
            )
        for tick in range(1, len(self.states)):
            self.moves.append(
                Moves(
                    {
                        drone_id: hub
                        for drone_id, hub in self.states[tick].items()
                        if self.states[tick - 1][drone_id]
                        != self.states[tick][drone_id]
                    }
                )
            )
