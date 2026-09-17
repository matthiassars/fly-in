from typing import Dict

from map import Map, Hub
from planner import State, Planner


class Moves(Dict[int, Hub]):
    def print(self) -> None:
        print(
            " ".join(f"D{drone_id}-{self[drone_id].name}" for drone_id in self)
        )


class Simulation:
    def __init__(self, map: Map) -> None:
        self.map = map
        states = Planner(map).states
        self.turns: list[Moves] = []
        for state_id in range(1, len(Planner(map).states)):
            self.turns.append(
                self.state_to_moves(states[state_id - 1], states[state_id])
            )

    def state_to_moves(self, old_state: State, state: State) -> Moves:
        moves = Moves({})
        for drone_id in range(self.map.nb_drones):
            old_hub = old_state.get_hub(drone_id)
            hub = state.get_hub(drone_id)
            if old_hub != hub:
                moves[drone_id] = hub
        return moves

    def print(self) -> None:
        for moves in self.turns:
            moves.print()
