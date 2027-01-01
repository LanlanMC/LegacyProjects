import random

import pygame

from constants import *
from judgement_line import JudgementLine
from note import *
from pygamefps import *


class Main:
    def __init__(self):
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption("Rhythm Game Simulator")

        self.clock = pygame.time.Clock()
        self.fps_counter = Timer(1024)
        pygame.time.set_timer(pygame.USEREVENT, int(PACE * 1000))

        self.notes: list[Note] = [Note(random.randint(0, 3))]
        self.judgement_line = JudgementLine(self)

        self.font = pygame.font.SysFont("Consolas", 24)

    def add_note(self):
        candidates = [0, 1, 2, 3]
        if self.notes:
            candidates.remove(self.notes[-1].track_index.as_int)
        index = random.choice(candidates)
        note = Note(index)
        self.notes.append(note)
        return note

    def handle_events(self):
        for event in pygame.event.get():
            match event.type:
                case pygame.KEYDOWN:
                    match event.key:
                        case pygame.K_ESCAPE:
                            pygame.event.post(pygame.event.Event(pygame.QUIT))
                        case pygame.K_z:
                            self.judgement_line.judge(0)
                        case pygame.K_x:
                            self.judgement_line.judge(1)
                        case pygame.K_n:
                            self.judgement_line.judge(2)
                        case pygame.K_m:
                            self.judgement_line.judge(3)
                case pygame.USEREVENT:
                    self.add_note().update()
                case pygame.QUIT:
                    pygame.quit()
                    exit()

    def render(self):
        self.screen.fill((0, 0, 0))

        for note in self.notes:
            note.render(self.screen)
        self.judgement_line.render(self.screen)

        fps_info = self.font.render(f"FPS: {self.fps_counter.get_current():.2f} "
                                    f"(AVG: {self.fps_counter.get_avg():.2f} / "
                                    f"1%LOW: {self.fps_counter.get_1low():.2f})",
                                    True, (255, 255, 255))
        self.screen.blit(fps_info, (0, 0))

        pygame.display.flip()

    def run(self):
        while True:
            for note in self.notes[:]:
                note.update()
                if note.state == "vanish":
                    self.notes.remove(note)

            self.handle_events()

            self.render()

            self.fps_counter.frame_fps(self.clock.get_fps())
            self.clock.tick()


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        import ctypes

        try:
            # noinspection PyUnresolvedReferences
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except AttributeError:
            pass


    pygame.init()

    simulator = Main()
    simulator.run()
