import time as t


class Timer:
    """Timer class used in CPS Test"""

    def __init__(self, delta=10):
        self.begin = None
        self.delta = delta

    def elapsed(self):
        if self.begin is None:
            raise Exception("Timer was not started yet")
        return t.time() - self.begin

    def is_end(self) -> bool:
        return self.elapsed() > self.delta

    def start(self):
        self.begin = t.time()
