from map import Hub, Map
from dataclasses import dataclass


@dataclass
class Drone:
    id: int
    hub: Hub


class Simulation:
    def __init__(self, map: Map, nb_drones: int) -> None:
        self.map = map
        self.drones = [
            Drone(hub=map.start_hub, id=i) for i in range(nb_drones)
        ]

    def step(self) -> None: ...
