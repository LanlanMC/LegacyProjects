from typing import Tuple

import pygame

import animations


class Button(pygame.Rect):
    def __init__(self, window: pygame.surface.Surface, color, size, pos: Tuple[int, int],
                 animation: animations.BaseEase = None,
                 font: str = 'Microsoft YaHei UI', font_args: dict = None, text: str = ''):
        """
        :param font_args: ``{'size': font_size, 'color': font_color,
         'bold': is_font_bold, 'italic': is_font_italic'}``
        """
        super().__init__(0, 0, 0, 0)

        self.topleft = self.actual_pos = pos
        self.size = size

        self.window = window
        self.color = color
        self.animation = animation
        if font_args is not None:
            self.font_color = font_args["color"]
            self.font = pygame.font.SysFont(font, font_args['size'], font_args['bold'], font_args['italic'])
            self.text = text

    def render(self, method):
        if self.animation is not None:
            self.topleft = (int(getattr(self.animation, method)()), self.actual_pos[1])
        pygame.draw.rect(self.window, self.color, self, 0, border_radius=8)
        if hasattr(self, 'text') and not self.text.isspace():
            _ = self.font.render(self.text, True, self.font_color)
            self.window.blit(_, (self.centerx - _.get_width() / 2, self.centery - _.get_height() / 2))
