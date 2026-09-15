from map import Map, Hub
from planner import Planner

from typing import Dict


class Simulation:
    State = Dict[int, Hub]

    def __init__(self, planner: Planner) -> None:
        self.map: Map = planner.map
        self.states: list[Simulation.State] = []
        for pl_state in planner.states:
            self.states.append(self.pl_to_sim_state(pl_state))

    def pl_to_sim_state(self, pl_state: Planner.State) -> "Simulation.State":
        sim_state: Simulation.State = {}
        for drone_id in range(self.map.nb_drones):
            sim_state[drone_id] = next(
                (hub for hub in self.map.hubs if drone_id in pl_state[hub]),
                None,
            )
