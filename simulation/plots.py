import matplotlib.pyplot as plt
import numpy as np
import os
from recorder import SimulationRecorder

def generate_plots(
    recorder: SimulationRecorder,
    output_dir: str,
    body_colors: dict[str, str],
    time_divisor: float = 24 * 60 * 60,
    time_label: str = 'Zeit [d]',
) -> None:
    os.makedirs(output_dir, exist_ok=True)

    times = recorder.get_times() / time_divisor
    body_names = recorder.body_names

    _plot_property(
        times, recorder, body_names, body_colors,
        property_name='speed',
        title='Geschwindigkeit',
        ylabel='Geschwindigkeit [m/s]',
        time_label=time_label,
        output_path=os.path.join(output_dir, 'speed.png'),
    )

    _plot_property(
        times, recorder, body_names, body_colors,
        property_name='kinetic_energy',
        title='Kinetische Energie',
        ylabel='Kinetische Energie [J]',
        time_label=time_label,
        output_path=os.path.join(output_dir, 'kinetic_energy.png'),
        y_scale='log',
        add_total_graph=True,
    )

    _plot_property(
        times, recorder, body_names, body_colors,
        property_name='momentum',
        title='Impuls',
        ylabel='Impuls [kg*m/s]',
        time_label=time_label,
        output_path=os.path.join(output_dir, 'momentum.png'),
        y_scale='log',
        add_total_graph=True,
        total_values=recorder.get_total_vector_magnitude('momentum_x', 'momentum_y'),
    )

    _plot_property(
        times, recorder, body_names, body_colors,
        property_name='gravitational_potential_energy',
        title='Gravitationspotentialenergie',
        ylabel='Energie [J]',
        time_label=time_label,
        output_path=os.path.join(output_dir, 'gravitational_potential_energy.png'),
        add_total_graph=True,
    )

    _plot_property(
        times, recorder, body_names, body_colors,
        property_name='total_energy',
        title='Gesamtenergie (Kinetisch + Gravitationspotential)',
        ylabel='Energie [J]',
        time_label=time_label,
        output_path=os.path.join(output_dir, 'total_energy.png'),
        add_total_graph=True,
    )

    au_in_m = 1.495978707e11

    _plot_trajectory(
        recorder, body_names, body_colors,
        unit_size=au_in_m,
        title='Trajektorien',
        output_path=os.path.join(output_dir, 'trajectory.png'),
    )

    print(f'Plots gespeichert in: {output_dir}')

def _plot_property(
    times: np.ndarray,
    recorder: SimulationRecorder,
    body_names: list[str],
    body_colors: dict[str, str],
    property_name: str,
    title: str,
    ylabel: str,
    time_label: str,
    output_path: str,
    y_scale: str = 'linear',
    add_total_graph: bool = False,
    total_values: np.ndarray | None = None,
) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.set_facecolor('#0d0d1a')
    ax.set_facecolor('#1a1a2e')

    n = len(times)
    total = 0
    for name in body_names:
        values = recorder.get_values(name, property_name)[:n]
        color = body_colors.get(name, 'white')
        ax.plot(times, values, color=color, label=name, lw=1.2)
        total += values

    if add_total_graph:
        if total_values is not None:
            total = total_values[:n]
        ax.plot(times, total, color='white', label='Total', lw=1.2)

    ax.set_title(title, color='white', fontsize=14)
    ax.set_xlabel(time_label, color='white')
    ax.set_ylabel(ylabel, color='white')
    ax.set_yscale(y_scale)
    ax.tick_params(colors='white')
    ax.grid(True, alpha=0.3, color='gray')
    ax.legend(facecolor='#1a1a2e', edgecolor='gray', labelcolor='white')

    if y_scale == 'log':
        values = [recorder.get_values(name, property_name)[:n] for name in body_names]

        if add_total_graph:
            values.append(total)

        y_vals = np.concatenate(values)
        positive = y_vals[y_vals > 0]
        if len(positive) > 0:
            ax.set_ylim(positive.min() * 0.5, positive.max() * 2.0)

    for spine in ax.spines.values():
        spine.set_color('gray')

    fig.tight_layout()
    fig.savefig(output_path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f'{os.path.basename(output_path)}')

def _plot_trajectory(
    recorder: SimulationRecorder,
    body_names: list[str],
    body_colors: dict[str, str],
    unit_size: float,
    title: str,
    output_path: str,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 10))
    fig.set_facecolor('#0d0d1a')
    ax.set_facecolor('#1a1a2e')
    ax.set_aspect('equal')

    for name in body_names:
        px, py = recorder.get_positions(name)
        color = body_colors.get(name, 'white')
        ax.plot(px / unit_size, py / unit_size, color=color, label=name, lw=0.8)

    ax.set_title(title, color='white', fontsize=14)
    ax.set_xlabel('x [AU]', color='white')
    ax.set_ylabel('y [AU]', color='white')
    ax.tick_params(colors='white')
    ax.grid(True, alpha=0.3, color='gray')
    ax.legend(facecolor='#1a1a2e', edgecolor='gray', labelcolor='white')

    for spine in ax.spines.values():
        spine.set_color('gray')

    fig.tight_layout()
    fig.savefig(output_path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f'{os.path.basename(output_path)}')
