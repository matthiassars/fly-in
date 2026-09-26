from typing import Dict, List
from copy import deepcopy


from map import Zone, Hub, Connection, HubConnection, Map


class State(Dict[int, HubConnection]):
    def nb_drones(self, hub_conn: HubConnection) -> int:
        return sum(self[drone_id] == hub_conn for drone_id in self)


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
        self.plan_moves()

    def get_state(self, tick: int) -> State:
        while tick >= len(self.states):
            self.states.append(deepcopy(self.states[-1]))
        return self.states[tick]

    def nb_drones(self, tick: int, hub_conn: HubConnection) -> int:
        if tick >= len(self.states):
            return 0
        n = self.states[tick].nb_drones(hub_conn)
        if isinstance(hub_conn, Hub):
            n += sum(
                self.states[tick].nb_drones(conn)
                for conn in self.map.adjacent[hub_conn]
            )
        return n

    def is_available(self, tick: int, hub: Hub, neighbor: Hub) -> bool:
        conn = self.map.get_connection(hub, neighbor)

        return self.nb_drones(tick + 1, neighbor) < neighbor.max_drones
        # if neighbor.zone != Zone.RESTRICTED:
        #     return self.nb_drones(tick + 1, neighbor) < neighbor.max_drones
        # conn = self.map.get_connection(hub, neighbor)
        # return (
        #     self.nb_drones(tick + 1, conn) < conn.capacity
        #     and self.nb_drones(tick + 1, neighbor) < neighbor.max_drones
        #     and self.nb_drones(tick + 2, neighbor) < neighbor.max_drones
        # )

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
                        tick, hub, neighbor
                    ):
                        distances[neighbor] = tick + (
                            2 if neighbor.zone == Zone.RESTRICTED else 1
                        )
            tick += 1
        return distances

    def add_drone(self, drone_id: int) -> None:
        distances: dict[Hub, int] = self.get_distances()
        # print(
        #     f"drone {drone_id}  distances:",
        #     ", ".join(f"{hub.name} {distances[hub]}" for hub in self.map.hubs),
        # )

        hub_conn: HubConnection = self.map.start_hub
        for tick in reversed(range(len(self.states))):
            self.states[tick][drone_id] = hub_conn
            # print(f"    drone: {drone_id}  tick: {tick}  hub: {hub.name}")
            # print(
            #     "        neighbors:",
            #     ", ".join(f"{n.name} ({distances[n]})" for n in neighbors),
            # )
            if isinstance(hub_conn, Hub):
                candidate_hubs: list[Hub] = [
                    neighbor
                    for neighbor in self.map.neighbors[hub_conn]
                    if 0 <= distances[neighbor] < distances[hub_conn]
                ]
                priority_hubs: list[Hub] = [
                    hub for hub in candidate_hubs if hub.zone == Zone.PRIORITY
                ]
                next_hubs = priority_hubs or candidate_hubs
                if next_hubs:
                    if next_hubs[0].zone == Zone.RESTRICTED:
                        hub_conn = next(
                            conn
                            for conn in self.map.adjacent[hub_conn]
                            if conn.other(hub_conn) == next_hubs[0]
                        )
                    else:
                        hub_conn = next_hubs[0]
            else:
                prev_hub: Hub = self.states[tick + 1][drone_id]
                hub_conn = hub_conn.other(prev_hub)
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
                        drone_id: hub_conn
                        for drone_id, hub_conn in self.states[tick].items()
                        if self.states[tick - 1][drone_id]
                        != self.states[tick][drone_id]
                    }
                )
            )
