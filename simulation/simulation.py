import numpy as np
from body import Body
from itertools import combinations
from collections import namedtuple

SlowmotionTime = namedtuple('SlowmotionTime', ['time_point', 'time_margin', 'time_dilation'])

class Simulation:
    def __init__(self, step_time: float, gravity_constant: float) -> None:
        self._bodies: list[Body] = []
        self._current_time: float = 0
        self._accelerations: dict[Body, np.ndarray] | None = None
        self._slowmotion_times: list[SlowmotionTime] = []
        self._step_time = step_time
        self._gravity_constant = gravity_constant
        self._colliding_pairs: set[tuple[str, str]] = set()

    @property
    def time(self) -> float:
        return self._current_time

    @property
    def bodies(self) -> tuple[Body, ...]:
        return tuple(self._bodies)

    @property
    def step_time(self) -> float:
        return self._step_time

    @property
    def gravity_constant(self) -> float:
        return self._gravity_constant

    @property
    def slowmotion_times(self) -> tuple[SlowmotionTime, ...]:
        return tuple(self._slowmotion_times)

    def add_slowmotion_time(self, slowmotion_time: SlowmotionTime):
        self._slowmotion_times.append(slowmotion_time)

    def add_body(self, body: Body) -> None:
        self._bodies.append(body)

    def copy(self) -> Simulation:
        copy = Simulation(self._step_time, self._gravity_constant)
        for body in self._bodies:
            copy.add_body(body.copy())
        return copy

    def find_body_by_name(self, name: str) -> Body:
        return next(body for body in self._bodies if body.name == name)

    def step(self) -> None:
        if self._accelerations is None:
            self._accelerations = self._compute_accelerations()
        self._accelerations = self._verlet_integrate(self._accelerations)

    def _apply_collisions(self) -> None:
        still_colliding: set[tuple[str, str]] = set()

        for body_a, body_b in combinations(self._bodies, 2):
            pair_key = (body_a.name, body_b.name)

            if not body_a.collides_with(body_b):
                continue

            still_colliding.add(pair_key)

            if pair_key in self._colliding_pairs:
                continue

            normal = body_a.direction_to(body_b)
            tangent = np.array([-normal[1], normal[0]])

            v_n_a = np.dot(normal, body_a.velocity)
            v_t_a = np.dot(tangent, body_a.velocity)
            v_n_b = np.dot(normal, body_b.velocity)
            v_t_b = np.dot(tangent, body_b.velocity)

            total_mass = body_a.mass + body_b.mass
            new_v_n_a = (v_n_a * (body_a.mass - body_b.mass) + 2 * body_b.mass * v_n_b) / total_mass
            new_v_n_b = (v_n_b * (body_b.mass - body_a.mass) + 2 * body_a.mass * v_n_a) / total_mass

            body_a.velocity = new_v_n_a * normal + v_t_a * tangent
            body_b.velocity = new_v_n_b * normal + v_t_b * tangent

            dist = body_a.distance_to(body_b)
            overlap = (body_a.radius + body_b.radius) - dist
            if overlap > 0:
                shift = normal * (overlap / 2 + 1.0)
                body_a.position -= shift
                body_b.position += shift

        self._colliding_pairs = still_colliding

    def _compute_accelerations(self) -> dict[Body, np.ndarray]:
        accelerations = {body: np.zeros(2) for body in self._bodies}

        for body_a, body_b in combinations(self._bodies, 2):
            force = body_a.gravitational_force(body_b, self._gravity_constant)
            direction = body_a.direction_to(body_b)

            if body_a.mass > 0:
                accelerations[body_a] += direction * (force / body_a.mass)
            if body_b.mass > 0:
                accelerations[body_b] -= direction * (force / body_b.mass)

        return accelerations

    def _get_time_dilation(self) -> float:
        dilation = 1.0

        for smt in self._slowmotion_times:
            window_start = smt.time_point - smt.time_margin
            window_end = smt.time_point + smt.time_margin

            if window_start <= self._current_time <= window_end:
                dilation *= smt.time_dilation

        return dilation

    def _make_sure_slowmotion_unskipped(self, delta_time: float) -> float:
        for smt in self._slowmotion_times:
            window_start = smt.time_point - smt.time_margin
            window_end = smt.time_point + smt.time_margin

            if self._current_time < window_start < self._current_time + delta_time:
                return window_start - self._current_time

            if self._current_time < window_end < self._current_time + delta_time:
                return window_end - self._current_time

        return delta_time

    def _verlet_integrate(self, current: dict[Body, np.ndarray]) -> dict[Body, np.ndarray]:
        delta_time = self._step_time * self._get_time_dilation()
        delta_time = self._make_sure_slowmotion_unskipped(delta_time)

        for body in self._bodies:
            body.position += body.velocity * delta_time + 0.5 * current[body] * delta_time ** 2

        updated = self._compute_accelerations()

        for body in self._bodies:
            body.velocity += 0.5 * (current[body] + updated[body]) * delta_time

        self._apply_collisions()

        self._current_time += delta_time

        return updated