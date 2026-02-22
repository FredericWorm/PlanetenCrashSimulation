from abc import ABC, abstractmethod
import numpy as np
from matplotlib.axes import Axes
from recorder import SimulationRecorder

class Panel(ABC):
    @abstractmethod
    def setup(self, ax: Axes, recorder: SimulationRecorder) -> None:
        pass

    @abstractmethod
    def update(self, recorder: SimulationRecorder, step_index: int) -> list:
        pass

    @abstractmethod
    def get_artists(self) -> list:
        pass

class OrbitalViewPanel(Panel):
    def __init__(
        self,
        title: str,
        xlabel: str,
        ylabel: str,
        body_styles: dict[str, tuple[int, str]],
        trail_styles: dict[str, tuple[str, float, float]],
        trail_length: int,
        unit_size: float,
        center_body_name: str | None = None,
        axis_limit: float | None = None,
        axis_limit_absolute: float | None = None,
        default_marker_size: float = 30,
        default_marker_color: str = 'white',
        time_label: bool = False,
        time_label_font_size: int = 9,
        seconds_per_day: float = 86400,
    ):
        self._title = title
        self._xlabel = xlabel
        self._ylabel = ylabel
        self._body_styles = body_styles
        self._trail_styles = trail_styles
        self._trail_length = trail_length
        self._unit_size = unit_size
        self._center_body_name = center_body_name
        self._axis_limit = axis_limit
        self._axis_limit_absolute = axis_limit_absolute
        self._default_marker_size = default_marker_size
        self._default_marker_color = default_marker_color
        self._time_label = time_label
        self._time_label_font_size = time_label_font_size
        self._seconds_per_day = seconds_per_day

        self._ax: Axes | None = None
        self._markers: dict = {}
        self._trail_lines: dict = {}
        self._elapsed_time_text = None
        self._body_names: list[str] = []

    def setup(self, ax: Axes, recorder: SimulationRecorder) -> None:
        self._ax = ax
        self._body_names = recorder.body_names
        ax.set_aspect('equal')
        ax.set_facecolor('#1a1a2e')
        ax.set_title(self._title)
        ax.set_xlabel(self._xlabel)
        ax.set_ylabel(self._ylabel)
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        ax.grid(True, alpha=0.3, color='gray')

        for name in self._body_names:
            size, color = self._body_styles.get(
                name, (self._default_marker_size, self._default_marker_color)
            )
            self._markers[name] = ax.scatter(
                [], [], s=size, color=color, label=name
            )

        for name, (color, line_width, alpha) in self._trail_styles.items():
            self._trail_lines[name], = ax.plot(
                [], [], color=color, lw=line_width, alpha=alpha
            )

        if self._time_label:
            self._elapsed_time_text = ax.text(0, 0, '', color='black', fontsize=self._time_label_font_size, ha='center', va='center')

    def update(self, recorder: SimulationRecorder, step_index: int) -> list:
        artists = []

        center_x, center_y = 0.0, 0.0
        if self._center_body_name:
            cx_arr = recorder.get_values(self._center_body_name, 'position_x')
            cy_arr = recorder.get_values(self._center_body_name, 'position_y')
            center_x = cx_arr[step_index]
            center_y = cy_arr[step_index]

        for name in self._body_names:
            px_arr = recorder.get_values(name, 'position_x')
            py_arr = recorder.get_values(name, 'position_y')
            px = (px_arr[step_index] - center_x) / self._unit_size
            py = (py_arr[step_index] - center_y) / self._unit_size

            self._markers[name].set_offsets([[px, py]])
            artists.append(self._markers[name])

            if name in self._trail_lines:
                start = max(0, step_index - self._trail_length + 1)
                if self._center_body_name:
                    cx_slice = recorder.get_values(self._center_body_name, 'position_x')[start:step_index + 1]
                    cy_slice = recorder.get_values(self._center_body_name, 'position_y')[start:step_index + 1]
                    trail_x = (px_arr[start:step_index + 1] - cx_slice) / self._unit_size
                    trail_y = (py_arr[start:step_index + 1] - cy_slice) / self._unit_size
                else:
                    trail_x = px_arr[start:step_index + 1] / self._unit_size
                    trail_y = py_arr[start:step_index + 1] / self._unit_size
                self._trail_lines[name].set_data(trail_x, trail_y)
                artists.append(self._trail_lines[name])

        if self._axis_limit is not None:
            self._ax.set_xlim(-self._axis_limit, self._axis_limit)
            self._ax.set_ylim(-self._axis_limit, self._axis_limit)

        if self._axis_limit_absolute is not None:
            self._ax.set_xlim(-self._axis_limit_absolute, self._axis_limit_absolute)
            self._ax.set_ylim(-self._axis_limit_absolute, self._axis_limit_absolute)

        if self._elapsed_time_text is not None and self._center_body_name:
            elapsed_days = recorder.get_times()[step_index] / self._seconds_per_day
            self._elapsed_time_text.set_position((0, 0))
            self._elapsed_time_text.set_text(f't = {elapsed_days:.1f} d')
            artists.append(self._elapsed_time_text)

        return artists

    def get_artists(self) -> list:
        artists = list(self._markers.values()) + list(self._trail_lines.values())
        if self._elapsed_time_text is not None:
            artists.append(self._elapsed_time_text)
        return artists


class TimeSeriesPanel(Panel):
    def __init__(
        self,
        title: str,
        ylabel: str,
        property_name: str,
        body_names: list[str],
        colors: dict[str, str],
        time_divisor: float = 86400,
        time_label: str = 'Zeit [d]',
        y_scale: str = 'linear',
        add_total_graph: bool = False,
        total_vector_components: tuple[str, str] | None = None,
    ):
        self._title = title
        self._ylabel = ylabel
        self._property_name = property_name
        self._body_names = body_names
        self._colors = colors
        self._time_divisor = time_divisor
        self._time_label = time_label
        self._y_scale = y_scale
        self._add_total_graph = add_total_graph
        self._total_vector_components = total_vector_components

        self._ax: Axes | None = None
        self._lines: dict = {}

    def setup(self, ax: Axes, recorder: SimulationRecorder) -> None:
        self._ax = ax
        ax.set_title(self._title)
        ax.set_xlabel(self._time_label)
        ax.set_ylabel(self._ylabel)
        ax.set_facecolor('#1a1a2e')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        ax.set_yscale(self._y_scale)
        ax.grid(True, alpha=0.3, color='gray')

        for name in self._body_names:
            color = self._colors.get(name, 'white')
            self._lines[name], = ax.plot([], [], color=color, label=name, lw=1.2)

        if self._add_total_graph:
            self._lines['Total'], = ax.plot([], [], color='white', label='Total', lw=1.2)

        ax.legend(loc='upper right', fontsize=7, facecolor='#1a1a2e', edgecolor='gray', labelcolor='white')

        # Pre-compute fixed axis limits from the full dataset
        times = recorder.get_times() / self._time_divisor
        if len(times) > 1:
            ax.set_xlim(times[0], times[-1])

        all_values = []
        total = 0
        for name in self._body_names:
            values = recorder.get_values(name, self._property_name)
            all_values.append(values)
            total += values

        if self._add_total_graph:
            if self._total_vector_components is not None:
                total = recorder.get_total_vector_magnitude(*self._total_vector_components)
            all_values.append(total)

        y_vals = np.concatenate(all_values)
        if self._y_scale == 'log':
            positive = y_vals[y_vals > 0]
            if len(positive) > 0:
                ax.set_ylim(positive.min() * 0.5, positive.max() * 2.0)
        else:
            y_min, y_max = np.nanmin(y_vals), np.nanmax(y_vals)
            if y_min < y_max:
                margin = (y_max - y_min) * 0.1 or 1.0
                ax.set_ylim(y_min - margin, y_max + margin)

    def update(self, recorder: SimulationRecorder, step_index: int) -> list:
        artists = []
        end = step_index + 1
        times = recorder.get_times()[:end] / self._time_divisor

        total = 0

        for name in self._body_names:
            values = recorder.get_values(name, self._property_name)[:end]
            total += values
            self._lines[name].set_data(times, values)
            artists.append(self._lines[name])

        if self._add_total_graph:
            if self._total_vector_components is not None:
                total = recorder.get_total_vector_magnitude(*self._total_vector_components)[:end]
            self._lines['Total'].set_data(times, total)
            artists.append(self._lines['Total'])

        return artists

    def get_artists(self) -> list:
        return list(self._lines.values())


class TrajectoryPanel(Panel):
    def __init__(
        self,
        title: str,
        body_names: list[str],
        colors: dict[str, str],
        unit_size: float,
        unit_label: str = 'AU',
    ):
        self._title = title
        self._body_names = body_names
        self._colors = colors
        self._unit_size = unit_size
        self._unit_label = unit_label

        self._ax: Axes | None = None
        self._lines: dict = {}

    def setup(self, ax: Axes, recorder: SimulationRecorder) -> None:
        self._ax = ax
        ax.set_aspect('equal')
        ax.set_title(self._title)
        ax.set_xlabel(f'x [{self._unit_label}]')
        ax.set_ylabel(f'y [{self._unit_label}]')
        ax.set_facecolor('#1a1a2e')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        ax.grid(True, alpha=0.3, color='gray')

        for name in self._body_names:
            color = self._colors.get(name, 'white')
            self._lines[name], = ax.plot([], [], color=color, label=name, lw=1.0)

        ax.legend(loc='upper right', fontsize=7, facecolor='#1a1a2e', edgecolor='gray', labelcolor='white')

    def update(self, recorder: SimulationRecorder, step_index: int) -> list:
        artists = []
        end = step_index + 1
        x_min = float('inf')
        x_max = float('-inf')
        y_min = float('inf')
        y_max = float('-inf')

        for name in self._body_names:
            px, py = recorder.get_positions(name)
            px = px[:end] / self._unit_size
            py = py[:end] / self._unit_size

            self._lines[name].set_data(px, py)
            artists.append(self._lines[name])

            if len(px) > 0:
                x_min = min(x_min, np.nanmin(px))
                x_max = max(x_max, np.nanmax(px))
                y_min = min(y_min, np.nanmin(py))
                y_max = max(y_max, np.nanmax(py))

        if x_min < x_max and y_min < y_max:
            x_margin = (x_max - x_min) * 0.1 or 0.1
            y_margin = (y_max - y_min) * 0.1 or 0.1
            margin = max(x_margin, y_margin)
            cx = (x_min + x_max) / 2
            cy = (y_min + y_max) / 2
            half = ((x_max - x_min) + (y_max - y_min)) / 4 + margin
            self._ax.set_xlim(cx - half, cx + half)
            self._ax.set_ylim(cy - half, cy + half)

        return artists

    def get_artists(self) -> list:
        return list(self._lines.values())
