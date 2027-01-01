import pygame

import animations
import settings


class Button(pygame.Rect):
    def __init__(self, window: pygame.surface.Surface, color, size, pos: tuple[int, int],
                 animation: animations.BaseEase = None, radius: int = 4,
                 font_size: int = None, font_color: int = 0xFFFFFFFF, text: str = ''):
        """
        :param font_size: ``{'size': font_size, 'color': font_color,
         'bold': is_font_bold, 'italic': is_font_italic'}``
        """
        super().__init__(0, 0, 0, 0)

        self.topleft = self.actual_pos = pos
        self.size = size
        self.radius = radius

        self.window = window
        self.color = color
        self.animation = animation
        if font_size is not None:
            self.font = pygame.font.Font("zh-cn.ttf", font_size)
            self.font_size = font_size
            self.font_color = font_color
            self.text = text

    def render(self):
        if self.animation is not None:
            self.topleft = (self.actual_pos[0], int(self.animation.updateout()))
        pygame.draw.rect(self.window, self.color, self, 0, border_radius=self.radius)
        if hasattr(self, 'text') and not self.text.isspace():
            _ = self.font.render(self.text, settings.antialiasing, self.font_color)
            self.window.blit(_, (self.centerx - _.get_width() / 2, self.centery - _.get_height() / 2))
