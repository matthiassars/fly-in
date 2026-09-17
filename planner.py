from typing import Dict

from map import Hub, Map


class State(Dict[Hub, list[int]]):
    def get_hub(self, drone_id: int) -> Hub:
        return next((hub for hub, ids in self.items() if drone_id in ids))


class Planner:
    def __init__(self, map: Map) -> None:
        self.map = map
        init_state = State({hub: [] for hub in self.map.hubs})
        init_state[self.map.start_hub] = list(range(self.map.nb_drones))
        self.states: list[State] = [init_state]
        self.make_plan()

    def make_plan(self):
        import random

        while len(self.states) < 5:
            state = State({hub: [] for hub in self.map.hubs})
            for hub in self.map.hubs:
                for drone_id in self.states[-1][hub]:
                    new_hub = random.choice(hub.connections).hub
                    state[new_hub].append(drone_id)
            self.states.append(state)
