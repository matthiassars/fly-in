from typing import Dict, Optional

from map import Hub, Map


class State(Dict[Hub, list[int]]):
    def get_hub(self, drone_id: int) -> Hub:
        return next((hub for hub, ids in self.items() if drone_id in ids))


class Planner:
    def __init__(self, map: Map) -> None:
        self.map = map
        target_state = State({hub: [] for hub in self.map.hubs})
        self.states: list[State] = [target_state]
        self.make_plan()
        # for i in range(len(self.states)):
        #     print(i)
        #     for hub, drone_ids in self.states[i].items():
        #         if drone_ids:
        #             print(f"    {hub.name} {drone_ids}")

    def make_plan(self): ...

    # for drone_id in reversed(range(self.map.nb_drones)):
    #     distances = self.get_distances()
    #     print(drone_id)
    #     for hub, dist in distances.items():
    #         print(f"    {hub.name} {dist}")
    #     hub = self.map.end_hub
    #     tick: int = 0
    #     while tick < len(self.states):
    #         next_tick = min(
    #             distances[conn.hub] for conn in hub.connections
    #         )
    #         if tick is next_tick:
    #             hub = next(
    #                 conn.hub
    #                 for conn in hub.connections
    #                 if distances[conn.hub] is next_tick
    #             )
    #         self.states[tick][hub].append(drone_id)
    #         tick += 1
    #     for tick in range(len(self.states)):
    #         print(f"    {tick}")
    #         for hub, drone_ids in self.states[tick].items():
    #             print(f"        {hub.name} {drone_ids}")

    def get_distances(self) -> dict[Hub, int]: ...

    # distances: dict[Hub, Optional[int]] = {
    #     hub: None for hub in self.map.hubs
    # }
    # frontier: list[Hub] = [self.map.end_hub]
    # tick: int = 0
    # while distances[self.map.start_hub] is None:
    #     if tick < len(self.states):
    #         self.states.append(
    #             State(
    #                 {
    #                     hub: list(ids)
    #                     for hub, ids in self.states[-1].items()
    #                 }
    #             )
    #         )
    #     new_frontier: list[Hub] = []
    #     for hub in frontier:
    #         distances[hub] = tick
    #         new_frontier.extend(
    #             [
    #                 conn.hub
    #                 for conn in hub.connections
    #                 if (
    #                     distances[conn.hub] is None
    #                     and len(self.states[tick][conn.hub])
    #                     < conn.hub.max_drones
    #                 )
    #             ]
    #         )
    #     tick += 1
    #     frontier = new_frontier
    # return distances
