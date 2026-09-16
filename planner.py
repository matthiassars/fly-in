from typing import Dict

from map import Hub, Map


class Planner:
    State = Dict[Hub, list[int]]

    def __init__(self, map: Map) -> None:
        self.map = map
        init_state: Planner.State = {hub: [] for hub in self.map.hubs}
        init_state[self.map.start_hub] = list(range(self.map.nb_drones))
        self.states: list[Planner.State] = [init_state]
        self.make_plan()

    def make_plan(self):
        import random

        while len(self.states) < 100:
            state: Planner.State = {hub: [] for hub in self.map.hubs}
            for hub in self.map.hubs:
                for drone_id in self.states[-1][hub]:
                    new_hub = random.choice(
                        [conn.hub for conn in hub.connections] + [hub]
                    )
                    state[new_hub].append(drone_id)
            self.states.append(state)
