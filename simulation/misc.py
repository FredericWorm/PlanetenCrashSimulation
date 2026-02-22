import numpy as np
from simulation import Simulation
from body import Body

def get_meteorite(
    base_simulation: Simulation,
    impact_time: float,
    relative_velocity: np.ndarray,
    meteorite_mass: float,
    meteorite_radius: float,
    planet_name_to_hit: str,
    meteorite_name: str,
) -> Body:
    if base_simulation.time != 0:
        print('get_meteorite funkt. nur wenn Simulation t = 0')
        return None

    if len(base_simulation.slowmotion_times) != 0:
        print('get_meteorite funkt. nur wenn Simulation keine Slowmotion hat')
        return None

    forwarded_simulation = base_simulation.copy()
    delta_time = forwarded_simulation.step_time
    backward_delta_time = -abs(delta_time)

    target_planet = forwarded_simulation.find_body_by_name(planet_name_to_hit)

    tracked = [(body, []) for body in forwarded_simulation.bodies]
    times: list[float] = []

    def record():
        times.append(forwarded_simulation.time)
        for body, history in tracked:
            history.append(body.position.copy())

    def lerp(positions: list[np.ndarray], t: float) -> np.ndarray:
        i = max(0, min(int(t / forwarded_simulation.step_time), len(times) - 2))
        frac = (t - times[i]) / (times[i + 1] - times[i])
        return positions[i] + (positions[i + 1] - positions[i]) * frac

    def meteorite_acceleration(t: float, pos: np.ndarray) -> np.ndarray:
        acc = np.zeros(2)
        for body, history in tracked:
            r_vec = lerp(history, t) - pos
            r = max(np.linalg.norm(r_vec), 1000.0)
            acc += forwarded_simulation.gravity_constant * body.mass * r_vec / r ** 3
        return acc

    record()

    steps_to_impact = int(impact_time / forwarded_simulation.step_time)
    for _ in range(steps_to_impact):
        forwarded_simulation.step()
        record()

    meteorite_position = target_planet.position.copy()
    meteorite_velocity = target_planet.velocity.copy() + relative_velocity

    t = impact_time

    for _ in range(steps_to_impact):
        a0 = meteorite_acceleration(t, meteorite_position)
        half_vel = meteorite_velocity + 0.5 * a0 * backward_delta_time
        meteorite_position += half_vel * backward_delta_time
        t += backward_delta_time
        a1 = meteorite_acceleration(t, meteorite_position)
        meteorite_velocity = half_vel + 0.5 * a1 * backward_delta_time

    return Body(meteorite_name, meteorite_mass, meteorite_position.copy(), meteorite_velocity.copy(), meteorite_radius)

def circular_orbit_speed(gravity_constant: float, central_mass: float, orbital_radius: float) -> float:
    return np.sqrt(gravity_constant * central_mass / orbital_radius)

def estimate_total_steps(simulation: Simulation, end_time: float) -> int:
    step_time = simulation.step_time
    base_steps = int(end_time / step_time)

    extra_steps = 0
    for smt in simulation.slowmotion_times:
        window_duration = 2 * smt.time_margin
        normal_steps = int(window_duration / step_time)
        slowmo_steps = int(window_duration / (step_time * smt.time_dilation))
        extra_steps += slowmo_steps - normal_steps

    return base_steps + extra_steps + 100