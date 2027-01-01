from time import time_ns
from typing import Literal

import pygame

from constants import *

__all__ = ["Note"]


class Index(int):
    @property
    def as_int(self) -> int:
        return int(self)

    @property
    def is_valid(self) -> bool:
        return 0 <= self <= 3

    @property
    def left(self) -> "Index":
        left = Index(self - 1)
        if left.is_valid:
            return left
        else:
            return self

    @property
    def right(self) -> "Index":
        right = Index(self + 1)
        if right.is_valid:
            return right
        else:
            return self


class Note:
    def __init__(self, track_index: Index | int):
        self.track_index = Index(track_index)
        self.track_pos = track_index * NOTE_SIZE + NOTE_SPACING * track_index + NOTE_MARGIN
        self.creation_time = time_ns() // 1_000_000   # in milliseconds

        self.state: Literal["alive", "perfect", "good", "miss", "vanish"] = "alive"
        self.position: tuple[int, int] = None

    def render(self, screen: pygame.Surface):
        match self.state:
            case "alive":
                pygame.draw.rect(screen, (253, 219, 65), (*self.position, NOTE_SIZE, NOTE_SIZE))
            case "perfect":
                anim_progress = min(1, (time_ns() // 1_000_000 - self.creation_time) / VANISH_DELAY)
                scaler = 1 + anim_progress / 4
                pygame.draw.rect(screen, (
                    int(32 * (1 - anim_progress)),
                    int(219 * (1 - anim_progress)),
                    int(11 * (1 - anim_progress))
                ), (
                    self.position[0] + (1 - scaler) * NOTE_SIZE // 2,
                    self.position[1] + (1 - scaler) * NOTE_SIZE // 2,
                    NOTE_SIZE * scaler,
                    NOTE_SIZE * scaler
                ))
            case "good":
                anim_progress = min(1, (time_ns() // 1_000_000 - self.creation_time) / VANISH_DELAY)
                scaler = 1 + anim_progress / 4
                pygame.draw.rect(screen, (
                    int(11 * (1 - anim_progress)),
                    int(121 * (1 - anim_progress)),
                    int(219 * (1 - anim_progress))
                ), (
                    self.position[0] + (1 - scaler) * NOTE_SIZE // 2,
                    self.position[1] + (1 - scaler) * NOTE_SIZE // 2,
                    NOTE_SIZE * scaler,
                    NOTE_SIZE * scaler
                ))
            case "miss":
                pygame.draw.rect(screen, (227, 12, 7), (*self.position, NOTE_SIZE, NOTE_SIZE))

    def update(self):
        delta_time = time_ns() // 1_000_000 - self.creation_time

        if self.state == "alive" or self.state == "miss":
            self.position = (self.track_pos, int(delta_time * NOTE_VEL / 1000 - NOTE_SIZE))
            if self.position[1] > SCREEN_SIZE[1]:
                self.state = "vanish"
        elif self.state == "perfect" or self.state == "good":
            if time_ns() // 1_000_000 - self.creation_time > VANISH_DELAY:
                self.state = "vanish"

        return self
