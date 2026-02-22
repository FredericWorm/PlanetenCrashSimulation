import numpy as np
from itertools import combinations
from simulation import Simulation

class SimulationRecorder:
    def __init__(self, simulation: Simulation, capacity: int = 1000) -> None:
        self._simulation = simulation
        self._capacity = capacity
        self._count = 0
        self._times = np.empty(capacity, dtype=np.float64)
        self._data: dict[str, dict[str, np.ndarray]] = {}

        for body in simulation.bodies:
            self._data[body.name] = {
                'position_x': np.empty(capacity, dtype=np.float64),
                'position_y': np.empty(capacity, dtype=np.float64),
                'velocity_x': np.empty(capacity, dtype=np.float64),
                'velocity_y': np.empty(capacity, dtype=np.float64),
                'speed': np.empty(capacity, dtype=np.float64),
                'kinetic_energy': np.empty(capacity, dtype=np.float64),
                'momentum': np.empty(capacity, dtype=np.float64),
                'momentum_x': np.empty(capacity, dtype=np.float64),
                'momentum_y': np.empty(capacity, dtype=np.float64),
                'gravitational_potential_energy': np.empty(capacity, dtype=np.float64),
                'total_energy': np.empty(capacity, dtype=np.float64),
            }

    @property
    def simulation(self) -> Simulation:
        return self._simulation

    @property
    def body_names(self) -> list[str]:
        return list(self._data.keys())

    @property
    def record_count(self) -> int:
        return self._count

    def _grow(self) -> None:
        new_capacity = self._capacity * 2
        new_times = np.empty(new_capacity, dtype=np.float64)
        new_times[:self._capacity] = self._times
        self._times = new_times

        for name in self._data:
            for key in self._data[name]:
                new_arr = np.empty(new_capacity, dtype=np.float64)
                new_arr[:self._capacity] = self._data[name][key]
                self._data[name][key] = new_arr

        self._capacity = new_capacity

    def record_step(self) -> None:
        if self._count >= self._capacity:
            self._grow()

        i = self._count
        self._times[i] = self._simulation.time

        for body in self._simulation.bodies:
            entry = self._data[body.name]
            entry['position_x'][i] = body.position[0]
            entry['position_y'][i] = body.position[1]
            entry['velocity_x'][i] = body.velocity[0]
            entry['velocity_y'][i] = body.velocity[1]
            speed = float(np.linalg.norm(body.velocity))
            entry['speed'][i] = speed
            entry['kinetic_energy'][i] = body.kinetic_energy
            entry['momentum'][i] = body.mass * speed
            entry['momentum_x'][i] = body.mass * body.velocity[0]
            entry['momentum_y'][i] = body.mass * body.velocity[1]
            entry['gravitational_potential_energy'][i] = 0.0

        G = self._simulation.gravity_constant
        for body_a, body_b in combinations(self._simulation.bodies, 2):
            u = body_a.gravitational_potential_energy(body_b, G)
            self._data[body_a.name]['gravitational_potential_energy'][i] += 0.5 * u
            self._data[body_b.name]['gravitational_potential_energy'][i] += 0.5 * u

        for body in self._simulation.bodies:
            entry = self._data[body.name]
            entry['total_energy'][i] = entry['kinetic_energy'][i] + entry['gravitational_potential_energy'][i]

        self._count += 1

    def step_and_record(self) -> None:
        self._simulation.step()
        self.record_step()

    def run(self, end_time: float) -> None:
        self.record_step()
        while self._simulation.time < end_time:
            self.step_and_record()

    def get_times(self) -> np.ndarray:
        return self._times[:self._count]

    def get_values(self, body_name: str, property_name: str) -> np.ndarray:
        return self._data[body_name][property_name][:self._count]

    def get_total_vector_magnitude(self, prop_x: str, prop_y: str) -> np.ndarray:
        total_x = np.zeros(self._count, dtype=np.float64)
        total_y = np.zeros(self._count, dtype=np.float64)
        for name in self._data:
            total_x += self._data[name][prop_x][:self._count]
            total_y += self._data[name][prop_y][:self._count]
        return np.sqrt(total_x ** 2 + total_y ** 2)

    def get_positions(self, body_name: str) -> tuple[np.ndarray, np.ndarray]:
        return (
            self.get_values(body_name, 'position_x'),
            self.get_values(body_name, 'position_y'),
        )
