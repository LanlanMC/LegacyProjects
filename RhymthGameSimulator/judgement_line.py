from time import time_ns
from typing import Literal

import pygame

from constants import *
from note import *


class JudgementLine:
    def __init__(self, game_object):
        self.y = SCREEN_SIZE[1] * 7 // 8
        self.width = 4
        self.note_fall_time = 1000 * (self.y + NOTE_SIZE // 2) / NOTE_VEL

        self.game_object = game_object

    def render(self, screen: pygame.Surface):
        pygame.draw.line(screen, (255, 255, 255), (0, self.y), (SCREEN_SIZE[0], self.y), self.width)

    def judge(self, key_index: Literal[0, 1, 2, 3]):
        note: Note
        for note in self.game_object.notes:
            if note.track_index != key_index or note.state != "alive":
                continue

            hit_delta = abs(time_ns() // 1000_000 - (self.note_fall_time + note.creation_time)) - DEVICE_LATENCY
            if hit_delta in PERFECT:
                note.state = "perfect"
                note.creation_time = time_ns() // 1000_000
            elif hit_delta in GOOD:
                note.state = "good"
                note.creation_time = time_ns() // 1000_000
            elif hit_delta in BAD:
                note.state = "miss"
            break
