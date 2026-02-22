import matplotlib.pyplot as plt
import matplotlib.animation as animation
from simulation import Simulation
from recorder import SimulationRecorder
from panels import Panel

class AnimationBuilder:
    def __init__(
        self,
        simulation: Simulation,
        recorder: SimulationRecorder,
        panels_grid: list[list[Panel]],
        figure_size: tuple[float, float],
        end_time: float,
    ):
        self._simulation = simulation
        self._recorder = recorder
        self._panels_grid = panels_grid
        self._figure_size = figure_size
        self._end_time = end_time
        self._figure = None
        self._axes = None

    def _run_simulation(self) -> None:
        self._recorder.record_step()
        step = 0
        while self._simulation.time < self._end_time:
            self._recorder.step_and_record()
            step += 1
            if step % 1000 == 0:
                print(f'Simulation: {self._simulation.time / self._end_time * 100:.1f}%', end='\r', flush=True)
        print(f'Simulation abgeschlossen: {self._recorder.record_count} Schritte')

    def _build_figure(self) -> None:
        n_rows = len(self._panels_grid)
        n_cols = max(len(row) for row in self._panels_grid)

        self._figure, self._axes = plt.subplots(
            n_rows, n_cols, figsize=self._figure_size,
            squeeze=False,
        )

        self._figure.set_facecolor('#0d0d1a')
        self._figure.subplots_adjust(hspace=0.35, wspace=0.3)

        for row_idx, row in enumerate(self._panels_grid):
            for col_idx, panel in enumerate(row):
                ax = self._axes[row_idx][col_idx]
                panel.setup(ax, self._recorder)

            for col_idx in range(len(row), n_cols):
                self._axes[row_idx][col_idx].set_visible(False)

    def save_video(
        self,
        output_file: str,
        fps: int = 60,
        dpi: int = 150,
        video_time_s: int = 30,
    ) -> None:
        self._run_simulation()
        self._build_figure()

        total_records = self._recorder.record_count
        total_frames = fps * video_time_s
        records_per_frame = total_records / total_frames

        def init_func():
            artists = []
            for row in self._panels_grid:
                for panel in row:
                    artists.extend(panel.get_artists())
            return artists

        def update_frame(frame_number):
            step_index = min(int(frame_number * records_per_frame), total_records - 1)
            updated_artists = []
            for row in self._panels_grid:
                for panel in row:
                    updated_artists.extend(panel.update(self._recorder, step_index))
            return updated_artists

        sim_animation = animation.FuncAnimation(
            self._figure, update_frame,
            init_func=init_func,
            frames=total_frames,
            interval=1000 / fps,
            blit=True,
            cache_frame_data=False,
        )

        sim_animation.save(
            output_file, fps=fps, dpi=dpi,
            progress_callback=lambda i, n: print(f'Bild {i} von {n}', end='\r', flush=True),
        )

        print(f'\nVideo gespeichert: {output_file}')

    def save_videos(
        self,
        output_prefix: str = 'simulation',
        fps: int = 60,
        dpi: int = 150,
        video_time_s: int = 30,
    ) -> None:
        self._run_simulation()

        total_records = self._recorder.record_count
        total_frames = fps * video_time_s
        records_per_frame = total_records / total_frames
        n_rows = len(self._panels_grid)
        row_height = self._figure_size[1] / n_rows

        for row_idx, row in enumerate(self._panels_grid):
            n_cols = len(row)
            fig, axes = plt.subplots(
                1, n_cols,
                figsize=(self._figure_size[0], row_height),
                squeeze=False,
            )
            fig.set_facecolor('#0d0d1a')
            fig.subplots_adjust(hspace=0.35, wspace=0.3)

            for col_idx, panel in enumerate(row):
                panel.setup(axes[0][col_idx], self._recorder)

            def make_init(panels):
                def init_func():
                    artists = []
                    for p in panels:
                        artists.extend(p.get_artists())
                    return artists
                return init_func

            def make_update(panels, recs_per_frame, total_recs):
                def update_frame(frame_number):
                    step_index = min(int(frame_number * recs_per_frame), total_recs - 1)
                    updated_artists = []
                    for p in panels:
                        updated_artists.extend(p.update(self._recorder, step_index))
                    return updated_artists
                return update_frame

            output_file = f'{output_prefix}_{row_idx}.mp4'
            sim_animation = animation.FuncAnimation(
                fig, make_update(row, records_per_frame, total_records),
                init_func=make_init(row),
                frames=total_frames,
                interval=1000 / fps,
                blit=True,
                cache_frame_data=False,
            )

            sim_animation.save(
                output_file, fps=fps, dpi=dpi,
                progress_callback=lambda i, n: print(f'[{output_file}] Bild {i} von {n}', end='\r', flush=True),
            )

            plt.close(fig)
            print(f'\nVideo gespeichert: {output_file}')

    def show(self) -> None:
        self._run_simulation()
        self._build_figure()

        total_records = self._recorder.record_count
        playback_fps = 60
        video_time_s = 30
        records_per_frame = total_records / (playback_fps * video_time_s)

        def init_func():
            artists = []
            for row in self._panels_grid:
                for panel in row:
                    artists.extend(panel.get_artists())
            return artists

        def update_frame(frame_number):
            step_index = min(int(frame_number * records_per_frame), total_records - 1)
            updated_artists = []
            for row in self._panels_grid:
                for panel in row:
                    updated_artists.extend(panel.update(self._recorder, step_index))
            return updated_artists

        animation.FuncAnimation(
            self._figure, update_frame,
            init_func=init_func,
            interval=1000 / playback_fps,
            blit=True,
            cache_frame_data=False,
        )

        # plt.show()