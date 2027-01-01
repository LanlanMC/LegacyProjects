import pygame

import settings
from animations import Linear

class Effect:
    def __init__(self, center_pos: tuple, *groups):
        super().__init__(*groups)

        self.center = center_pos
        self.alpha_ani = Linear(0, 128, 250)
        self.size_ani = Linear(1, 256, 250)

    def render(self, master: pygame.Surface):
        radius = int(self.size_ani.updatein())
        surface = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)

        alpha = int(128-self.alpha_ani.updatein())
        pygame.draw.circle(surface, settings.effect_color, (radius,)*2, radius)
        surface.set_colorkey("#FFFFFF")
        surface.set_alpha(alpha)

        master.blit(surface, (self.center[0] - radius, self.center[1] - radius))

    @property
    def t(self) -> float:
        return self.alpha_ani.t
