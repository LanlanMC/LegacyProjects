import random
from math import ceil


class Timer:
    """Frame-based FPS counter.
    Supports Current FPS, MAX FPS, AVG. FPS, 1%Low FPS, 0.1%Low FPS"""
    def __init__(self, max_len: int = 500):
        """:param max_len: Max number of frames to calculate FPS.
        """
        assert max_len > -2, f'max_len must be greater than -2, not {max_len}'
        self.frames = []
        self.max_len = max_len

    def __format__(self, format_spec: str) -> str:
        """`current` refers to the current FPS
        `max` refers to the max FPS
        `avg` refers to the average FPS
        `oneLow` refers to the 1%Low FPS
        `pointOneLow` refers to the 0.1%Low FPS
        """
        return format_spec.format(current=self.get_current(), max=self.get_max(), avg=self.get_avg(),
                                  oneLow=self.get_1low(), pointOneLow=self.get_1low())

    def __str__(self) -> str:
        """
        The precision is 0.1
        :return: ``FPS: CURRENT_FPS/MAX_FPS, AVG: AVG_FPS, 1%Low: 1%LOW_FPS``
        """
        if self.max_len == -1:  # self.get_max() method will no longer work
            string = f'FPS: {self.get_current():.1f}, AVG: {self.get_avg():.1f}, 1%Low: {self.get_1low():.1f}'
        else:
            string = f'FPS: {self.get_current():.1f}/{self.get_max():.1f}, AVG: {self.get_avg():.1f}, 1%Low: {self.get_1low():.1f}'

        return string

    def get_current(self):
        try:
            return self.frames[-1]
        except IndexError:
            return 0

    def get_max(self):
        """If ``max_len`` was set to -1, this method won't work anymore."""
        return max(self.frames) if self.frames else 0

    def get_avg(self):
        try:
            return sum(self.frames) / len(self.frames)
        except ZeroDivisionError:
            return 0

    def get_1low(self) -> float:
        """Get 1% Low"""
        frames = sorted(self.frames)
        low = ceil(len(frames) / 100)

        low_frames = frames[:low]
        avg = sum(low_frames) / low if low != 0 else 0
        return avg

    def get_point1low(self) -> float:
        """Get 0.1% Low"""
        frames = sorted(self.frames)
        low = ceil(len(frames) / 1000)

        low_frames = frames[:low]
        avg = sum(low_frames) / low if low != 0 else 0
        return avg

    def frame_fps(self, fps: float | int):
        """:param fps: An FPS to join calculation."""
        if (val_type := type(fps)) not in [float, int]:
            raise TypeError(f'FPS should be a float or int, not {val_type}.')
        self.frames.append(fps)

        if self.max_len != -1 and len(self.frames) > self.max_len:
            del self.frames[0]

    def frame_time(self, frame_time: float | int):
        """:param frame_time: A frame time to join calculation,
         will be converted to FPS by calculating its reciprocal."""
        assert frame_time > 0, f"frame_time should be a positive number, not {frame_time}"
        fps = 1 / frame_time
        self.frame_fps(fps)


if __name__ == '__main__':
    timer = Timer(-1)
    i = 0
    while True:
        i += 1
        timer.frame_fps(random.gauss(256, 32))
        print(f'\r{timer.get_current():.3f}FPS (MAX {timer.get_max():.3f}FPS, AVG {timer.get_avg():.3f}FPS,'
              f' 1%Low {timer.get_1low():.4f}FPS, 0.1%Low {timer.get_point1low():.4f}FPS), i={len(timer.frames)}', end='', sep='')
