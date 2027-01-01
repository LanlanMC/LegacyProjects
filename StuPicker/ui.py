# -*- coding: utf-8 -*-
import sys
import time

import pygame

from utils import *

__all__ = ["ok_box", "message_box", "number_input"]


def ok_box(screen: pygame.surface.Surface, text: str, title: str, back_pic: pygame.surface.Surface):
    screen_size = screen.get_size()

    audio_click = pygame.mixer.Sound('assets/audio/click.mp3')
    darken = pygame.surface.Surface(screen_size).convert_alpha()
    darken.fill((0, 0, 0, 120))
    message_box_img = pygame.image.load("assets/image/ok_box.png")
    a_font_title = pygame.font.Font('assets/hk4e_zh-cn.ttf', 26)
    a_font = pygame.font.Font('assets/hk4e_zh-cn.ttf', 20)
    result = False
    a_title = a_font_title.render(title, True, (80, 84, 95))
    text = text.split("\n")
    for it in range(len(text)):
        surface1 = pygame.surface.Surface(screen_size).convert_alpha()
        surface1.fill((0, 0, 0, 0))
        num = 0
        num1 = 0
        for j in text[it].split("*c"):
            num += 1
            if num >= 2:
                num = 0
            if num == 0:
                surface2 = a_font.render(j.split("*")[-1], True,
                                         (int(j.split("*")[0]), int(j.split("*")[1]), int(j.split("*")[2])))
                surface1.blit(surface2, (num1, 0))
            else:
                surface2 = a_font.render(j, True, (80, 84, 95))
                surface1.blit(surface2, (num1, 0))
            num1 += surface2.get_width()
        surface6 = pygame.surface.Surface(
            (num1, a_font.render(text[it], True, (80, 84, 95)).get_height())).convert_alpha()
        surface6.fill((0, 0, 0, 0))
        # noinspection PyTypeChecker
        text[it] = surface6
        surface6.blit(surface1, (0, 0))
    run = True
    while run:
        screen.blit(back_pic, (0, 0))
        screen.blit(darken, (0, 0))
        screen.blit(message_box_img, get_center(screen_size, message_box_img.get_size()))
        for it in range(len(text)):
            # noinspection PyTypeChecker
            screen.blit(text[it], ((get_xcenter(screen_size[0], text[it].get_width())),
                                   228 + (260 - 23 * len(text)) / 2 + 23 * it))
        screen.blit(a_title, (258 + (screen_size[1] - a_title.get_width()) / 2, 180))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.MOUSEBUTTONUP:
                mx, my = pygame.mouse.get_pos()
                if 654 < mx < 912 and 500 < my < 532:
                    run = False
                    result = True
                    audio_click.play()
                if 366 < mx < 618 and 500 < my < 532 or not (312 < mx < 970 and 151 < my < 568):
                    run = False
                    audio_click.play()
        pygame.display.flip()
    return result


def message_box(screen, text: str, title: str, back_pic: pygame.surface.Surface):
    screen_size = screen.get_size()

    audio_click = pygame.mixer.Sound('assets/audio/click.mp3')
    darken = pygame.surface.Surface((1280, 800)).convert_alpha()
    darken.fill((0, 0, 0, 120))
    message_box_img = pygame.image.load("assets/image/message_box.png")
    font_20 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 20)
    a_title = (pygame.font.Font('assets/hk4e_zh-cn.ttf', 26)
               .render(title, True, (80, 84, 95)))
    text = text.split("\n")
    for i in range(len(text)):
        surface1 = pygame.surface.Surface(screen.get_size()).convert_alpha()
        surface1.fill((0, 0, 0, 0))
        num = 0
        num1 = 0
        for j in text[i].split("*c"):
            num += 1
            if num >= 2:
                num = 0
            if num == 0:
                surface2 = font_20.render(j.split("*")[-1], True,
                                          (int(j.split("*")[0]), int(j.split("*")[1]), int(j.split("*")[2])))
                surface1.blit(surface2, (num1, 0))
            else:
                surface2 = font_20.render(j, True, (80, 84, 95))
                surface1.blit(surface2, (num1, 0))
            num1 += surface2.get_width()
        surface6 = pygame.surface.Surface(
            (num1, font_20.render(text[i], True, (80, 84, 95)).get_height())).convert_alpha()
        surface6.fill((0, 0, 0, 0))
        # noinspection PyTypeChecker
        text[i] = surface6
        surface6.blit(surface1, (0, 0))
    run = True
    while run:
        screen.blit(back_pic, (0, 0))
        screen.blit(darken, (0, 0))
        screen.blit(message_box_img, get_center(screen_size, message_box_img.get_size()))
        for i in range(len(text)):
            screen.blit(text[i],
                        (get_xcenter(screen_size[0], text[i].get_width()), 224 + (260 - 23 * len(text)) / 2 + 23 * i))
        screen.blit(a_title, (get_xcenter(screen_size[0], a_title.get_width()), 180))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.MOUSEBUTTONUP:
                mx, my = pygame.mouse.get_pos()
                if 472 < mx < 804 and 492 < my < 532 or not (300 < mx < 968 and 150 < my < 570):
                    run = False
                    audio_click.play()
        pygame.display.flip()


def number_input(background: pygame.surface.Surface, screen: pygame.surface.Surface, max_num: int, title: str,
                 text_original: int):
    screen_size = screen.get_size()

    pygame.init()
    audio_click = pygame.mixer.Sound('assets/audio/click.mp3')
    a_font_math = pygame.font.Font('assets/hk4e_zh-cn.ttf', 30)
    a_font_title = pygame.font.Font('assets/hk4e_zh-cn.ttf', 26)
    a_title = a_font_title.render(title, True, (205, 183, 162))
    run = True
    if not text_original:
        text = ""
    else:
        text = str(text_original)
    surface_input = a_font_math.render(str(text), True, (0, 0, 0))
    darken = pygame.surface.Surface((1280, 800)).convert_alpha()
    darken.fill((0, 0, 0, 120))
    img_input = pygame.image.load("assets/image/input.png")
    mouse_bi = pygame.surface.Surface((3, 25))
    mouse_bi.fill((0, 0, 0))
    while run:
        screen.fill((0, 0, 0))
        screen.blit(background, (0, 0))
        screen.blit(darken, (0, 0))
        screen.blit(img_input, get_center(screen_size, img_input.get_size()))
        screen.blit(surface_input, (get_xcenter(screen_size[0], surface_input.get_width()), 324))
        screen.blit(a_title, (312 + (656 - a_title.get_width()) / 2, 180))
        if int(time.time() * 1.6) % 2:
            screen.blit(mouse_bi,
                        (get_xcenter(screen_size[0], surface_input.get_width()) + 5 + surface_input.get_width(), 328))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if len(text) < max_num:
                    match event.key:
                        case pygame.K_1:
                            text += "1"
                        case pygame.K_2:
                            text += "2"
                        case pygame.K_3:
                            text += "3"
                        case pygame.K_4:
                            text += "4"
                        case pygame.K_5:
                            text += "5"
                        case pygame.K_6:
                            text += "6"
                        case pygame.K_7:
                            text += "7"
                        case pygame.K_8:
                            text += "8"
                        case pygame.K_9:
                            text += "9"
                        case pygame.K_0:
                            text += "0"
                if event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                surface_input = a_font_math.render(str(text), True, (0, 0, 0))
            elif event.type == pygame.MOUSEBUTTONUP:
                mx1, my1 = pygame.mouse.get_pos()
                if 656 < mx1 < 912 and 500 < my1 < 532:
                    run = False
                    audio_click.play()
                if 366 < mx1 < 621 and 500 < my1 < 532 or (900 < mx1 < 924 and 176 < my1 < 196) \
                        or not (312 < mx1 < 960 and 150 < my1 < 572):
                    run = False
                    text = -1
                    audio_click.play()
        pygame.display.flip()
    return int(text) if text else 0
