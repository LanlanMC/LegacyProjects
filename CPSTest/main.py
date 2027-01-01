import sys
import ctypes
from typing import List

import pygame

import animations
import settings
from effects import Effect
from button import Button
from timer import Timer
from pygamefps import FPSHost

# Initialize
ctypes.OleDLL('shcore').SetProcessDpiAwareness(1)
pygame.init()

window = pygame.display.set_mode(settings.window_size,
                                 pygame.HWACCEL * settings.use_hwaccel |
                                 pygame.SRCALPHA, vsync=settings.vsync)
pygame.display.set_caption("CPS测试")
icon = pygame.image.load("favicon.ico")
pygame.display.set_icon(icon)
del icon

clock = pygame.time.Clock()
fps_host = FPSHost(5000)
f3 = settings.default_f3 or __debug__
# Game state: 0-Before test  1-Testing  2-After test
game_state = 1

clicks = 0
timer = Timer(10)

# Fonts
hint = (pygame.font.Font("zh-cn.ttf", 40)
        .render('以你最快的速度点击这里', settings.antialiasing, '#E6E6E6')).convert_alpha()
fps_font = pygame.font.SysFont('Consolas', 12)
statistics_font = pygame.font.SysFont('Consolas', 24)
cps_font = pygame.font.SysFont('Consolas', 48)

# Button classes
click_area = Button(window, settings.click_area_color,
                    pos=((settings.window_size[0] - settings.click_area_size[0]) / 2, 12),
                    size=settings.click_area_size, radius=8)
retry_button = Button(window, settings.retry_button_color,
                      pos=((settings.window_size[0] - settings.retry_button_size[0]) // 2,
                           settings.window_size[1] - settings.retry_button_size[1] * 1.5),
                      size=settings.retry_button_size, font_size=32, text='重试')

# Effects
if not settings.no_effects:
    click_effects: List[Effect] = []


def handle_events():
    global clicks, f3, game_state
    for event in pygame.event.get():
        match event.type:
            case pygame.MOUSEBUTTONUP:
                mouse_pos = pygame.mouse.get_pos()
                match game_state:
                    case 1 if click_area.collidepoint(mouse_pos):
                        start_test()
                    case 2 if click_area.collidepoint(mouse_pos):
                        clicks += 1
                        if not settings.no_effects:
                            # noinspection PyTypeChecker
                            click_effects.append(Effect(mouse_pos))
                    case 3 if retry_button.collidepoint(mouse_pos):
                        game_state = 1
            case pygame.KEYUP:
                match event.key:
                    case pygame.K_F3:
                        f3 = not f3
                    case pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            case pygame.QUIT:
                pygame.quit()
                sys.exit()


def render():
    global game_state, window
    window.fill('#F0F3F9')
    click_area.render()
    if game_state != 1:
        _ = cps_font.render(str(clicks), settings.antialiasing, '#E6E6E6')
        window.blit(_, (click_area.centerx - _.get_width() // 2,
                        click_area.centery - _.get_height() // 2))

    match game_state:
        case 1:
            window.blit(hint, (click_area.centerx - hint.get_width() // 2,
                               click_area.centery - hint.get_height() // 2))
        case 2:
            if not settings.no_effects:
                for effect in click_effects:
                    if effect.t > effect.size_ani.d:
                        click_effects.remove(effect)
                        continue
                    effect.render(master=window)
        case 3:
            if not settings.no_effects:
                for effect in click_effects:
                    if effect.t > effect.size_ani.d:
                        click_effects.remove(effect)
                        continue
                    effect.render(master=window)
            pygame.draw.rect(window, "#F0F3F9", (retry_button.topleft, retry_button.size))
            retry_button.render()

    if f3:
        _ = fps_font.render(str(fps_host), settings.antialiasing, "#121212", "#F0F3F9")
        window.blit(_, (0, 0))
    if game_state not in (0, 1):
        cps = 0 if not timer.elapsed() else clicks / min(timer.elapsed(), timer.delta)
        _ = statistics_font.render(f"CPS: {cps:.3f}  Time: {min(timer.elapsed(), timer.delta):.3f}s",
                                   settings.antialiasing, "#121212")
        window.blit(_, (click_area.centerx - _.get_width() // 2, click_area.bottom))

    pygame.display.update()


def start_test():
    global game_state, clicks
    game_state = 2
    clicks = 0
    timer.delta = settings.test_time
    timer.start()


def end_test():
    global game_state
    game_state = 3


while True:
    handle_events()
    render()

    match game_state:
        case 0:
            ...
        case 1:
            ...
        case 2:
            if timer.is_end():
                end_test()
                retry_button.animation = animations.Back(b=settings.window_size[1],
                                                         c=-settings.retry_button_size[1] * 1.5,
                                                         d=167, s=2)
                continue
        case 3:
            if retry_button.animation is not None and retry_button.animation.t >= retry_button.animation.d:
                retry_button.animation = None

    clock.tick()
    fps_host.frame_fps(clock.get_fps())
