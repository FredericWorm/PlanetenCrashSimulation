import numpy as np
from simulation import Simulation, SlowmotionTime
from misc import circular_orbit_speed, get_meteorite, estimate_total_steps
from body import Body
from recorder import SimulationRecorder
from animation import AnimationBuilder
from panels import OrbitalViewPanel, TimeSeriesPanel, TrajectoryPanel
from plots import generate_plots

SECONDS_PER_HOUR = 3600
HOURS_PER_DAY = 24
SECONDS_PER_DAY = SECONDS_PER_HOUR * HOURS_PER_DAY
SECONDS_PER_YEAR = SECONDS_PER_DAY * 365
GRAVITY_CONSTANT = 6.67430e-11

AU = 1.495978707e11
METERS_PER_KM = 1000

def setup_simulation() -> Simulation:
    sun_name = 'Sonne'
    sun_mass = 1.989e30
    sun_radius = 6.9634e8

    earth_name = 'Erde'
    earth_mass = 5.9722e24
    earth_radius = 6.371e6
    earth_orbital_radius = 1.495978707e11

    moon_name = 'Mond'
    moon_mass = 7.342e22
    moon_radius = 1.7374e6
    moon_orbital_radius = 3.844e8

    simulation = Simulation(SECONDS_PER_HOUR, GRAVITY_CONSTANT)

    earth_speed = circular_orbit_speed(GRAVITY_CONSTANT, sun_mass, earth_orbital_radius)
    moon_speed = earth_speed + circular_orbit_speed(GRAVITY_CONSTANT, earth_mass, moon_orbital_radius)

    meteorite_impact_time = SECONDS_PER_YEAR
    meteorite_name = 'Meteorit'
    meteorite_mass = earth_mass * 4
    meteorite_radius = 2 * earth_radius
    meteorite_relative_velocity_at_impact = np.array([10000.0, -10000.0])

    simulation.add_body(Body(sun_name, sun_mass, np.array([0.0, 0.0]), np.array([0.0, 0.0]), sun_radius))
    simulation.add_body(Body(earth_name, earth_mass, np.array([earth_orbital_radius, 0.0]), np.array([0.0, earth_speed]), earth_radius))
    simulation.add_body(Body(moon_name, moon_mass, np.array([earth_orbital_radius + moon_orbital_radius, 0.0]), np.array([0.0, moon_speed]), moon_radius))

    simulation.add_body(get_meteorite(
        simulation,
        meteorite_impact_time,
        meteorite_relative_velocity_at_impact,
        meteorite_mass,
        meteorite_radius,
        earth_name,
        meteorite_name
    ))

    simulation.add_slowmotion_time(SlowmotionTime(meteorite_impact_time, SECONDS_PER_DAY, 0.01))

    return simulation


def setup_panels() -> list[list]:
    body_styles = {
        'Sonne': (5000, 'yellow'),
        'Erde': (50, 'blue'),
        'Mond': (13, 'gray'),
        'Meteorit': (100, 'red'),
    }

    trail_styles = {
        'Sonne': ('yellow', 1, 0.6),
        'Erde': ('blue', 1, 0.6),
        'Mond': ('gray', 1, 0.6),
        'Meteorit': ('red', 1, 0.6),
    }

    body_colors = {
        'Sonne': 'yellow',
        'Erde': 'blue',
        'Mond': 'gray',
        'Meteorit': 'red',
    }

    body_names = list(body_colors.keys())
    earth_zoom_margin_km = 0.003 * AU / (METERS_PER_KM * 100)

    sun_view = OrbitalViewPanel(
        title='Sonnen-Zentriert',
        xlabel='x [AU]', ylabel='y [AU]',
        body_styles=body_styles,
        trail_styles=trail_styles,
        trail_length=800,
        unit_size=AU,
        center_body_name='Sonne',
        axis_limit=1.2,
        time_label=True,
        time_label_font_size=9,
        seconds_per_day=SECONDS_PER_DAY,
    )

    earth_view = OrbitalViewPanel(
        title='Erd-Zentriert',
        xlabel='dx [100km]', ylabel='dy [100km]',
        body_styles=body_styles,
        trail_styles=trail_styles,
        trail_length=800,
        unit_size=METERS_PER_KM * 100,
        center_body_name='Erde',
        axis_limit_absolute=earth_zoom_margin_km,
    )

    speed_panel = TimeSeriesPanel(
        title='Geschwindigkeit',
        ylabel='v [m/s]',
        property_name='speed',
        body_names=body_names,
        colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
    )

    energy_panel = TimeSeriesPanel(
        title='Kinetische Energie',
        ylabel='E [J]',
        property_name='kinetic_energy',
        body_names=body_names,
        colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
        y_scale='log',
        add_total_graph=True,
    )

    momentum_panel = TimeSeriesPanel(
        title='Impuls',
        ylabel='p [kg*m/s]',
        property_name='momentum',
        body_names=body_names,
        colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
        y_scale='log',
        add_total_graph=True,
        total_vector_components=('momentum_x', 'momentum_y'),
    )

    gravitational_pe_panel = TimeSeriesPanel(
        title='Gravitationspotentialenergie',
        ylabel='E [J]',
        property_name='gravitational_potential_energy',
        body_names=body_names,
        colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
        add_total_graph=True,
    )

    total_energy_panel = TimeSeriesPanel(
        title='Gesamtenergie',
        ylabel='E [J]',
        property_name='total_energy',
        body_names=body_names,
        colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
        add_total_graph=True,
    )

    trajectory_panel = TrajectoryPanel(
        title='Trajektorien',
        body_names=body_names,
        colors=body_colors,
        unit_size=AU,
    )

    return [
        [sun_view, earth_view],
        [momentum_panel],
        [energy_panel],
        [gravitational_pe_panel],
        [total_energy_panel],
        [speed_panel],
        [trajectory_panel],
    ], body_colors

def main():
    end_time = SECONDS_PER_YEAR * 4

    simulation = setup_simulation()
    capacity = estimate_total_steps(simulation, end_time)
    recorder = SimulationRecorder(simulation, capacity)
    panels_grid, body_colors = setup_panels()

    builder = AnimationBuilder(
        simulation=simulation,
        recorder=recorder,
        panels_grid=panels_grid,
        figure_size=(20, 24),
        end_time=end_time,
    )

    builder.save_videos(
        output_prefix='simulation',
        fps=60,
        dpi=150,
        video_time_s=60,
    )

    generate_plots(
        recorder=recorder,
        output_dir='plots',
        body_colors=body_colors,
        time_divisor=SECONDS_PER_DAY,
    )

if __name__ == '__main__':
    main()
