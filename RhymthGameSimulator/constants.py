from range_helper import RangeHelper


__all__ = [
    "SCREEN_SIZE",

    "VANISH_DELAY",
    "NOTE_VEL",
    "NOTE_SPACING",
    "NOTE_MARGIN",
    "NOTE_SIZE",

    "PACE",

    "PERFECT",
    "GOOD",
    "BAD",

    "DEVICE_LATENCY"
]


SCREEN_SIZE = (800, 1200)

VANISH_DELAY = 186
NOTE_VEL = 2400
NOTE_SPACING = 100
NOTE_MARGIN = 80
NOTE_SIZE = 80

PACE = NOTE_SIZE / NOTE_VEL * 2

PERFECT = RangeHelper(0, 40)
GOOD = RangeHelper(40, 60)
BAD = RangeHelper(60, 100)

DEVICE_LATENCY = 0
