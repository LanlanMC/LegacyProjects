import ctypes
import inspect
import json
import os
import random
import sys
import threading
import time
from collections import deque

import moviepy.video.io.preview as vp
import numpy as np
import pygame
import pygame.image
from moviepy.editor import VideoFileClip

from ui import *
from utils import *

pygame.init()
ctypes.windll.shcore.SetProcessDpiAwareness(1)

SCREEN_SIZE = (1280, 720)

with open("assets/anNvbg/YnV0dG9uX2RpcmVjdGlvbg==", mode="rb") as f:
    content = decode(f.read())
    dict_location = json.loads(content)
with open('assets/anNvbg/b2JqZWN0X2lk==', mode="rb") as f:
    content = decode(f.read())
    dict_id = json.loads(content)

class BreakLoop(Exception):
    def __init__(self):
        self.value = 0

    def __str__(self):
        return repr(self.value)


def breakplay():
    raise BreakLoop


def _async_raise(tid, exctype):
    """raises the exception, performs cleanup if needed"""
    try:
        tid = ctypes.c_long(tid)
        if not inspect.isclass(exctype):
            exctype = type(exctype)
        res = ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, ctypes.py_object(exctype))
        if res == 0:
            raise ValueError("invalid thread id")
        elif res != 1:
            ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, None)
            raise SystemError("PyThreadState_SetAsyncExc failed")
    except Exception as e:
        print(f"{e.__class__.__name__}: {e}")


def preview(clip: VideoFileClip, eventa):
    skip = False
    video_flag = threading.Event()
    audio_flag = threading.Event()
    audiothread = threading.Thread(target=clip.audio.preview,
                                   args=(48000, 3000, 2, audio_flag, video_flag))
    audiothread.start()
    img = clip.get_frame(0)
    vp.imdisplay(img, screen)
    video_flag.set()
    audio_flag.wait()
    t0 = time.time()
    surface_blit = (pygame.font.Font('assets/hk4e_zh-cn.ttf', 20)
                    .render("跳过", True, (255, 255, 255)))
    for t in np.arange(1.0 / clip.fps, clip.duration - .001, 1.0 / clip.fps):
        img = clip.get_frame(t)
        try:
            for event in pygame.event.get():
                eventa(event)
        except BreakLoop:
            _async_raise(audiothread.ident, SystemExit)
            skip = True
            break
        t1 = time.time()
        time.sleep(max(0, t - (t1 - t0)))
        frame = pygame.transform.scale(pygame.surfarray.make_surface(img.swapaxes(0, 1)), SCREEN_SIZE)
        screen.blit(frame, (0, 0))
        screen.blit(surface_blit, (1140, 15))
        pygame.display.flip()
    return skip


def aff(event):
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
    if event.type == pygame.MOUSEBUTTONUP:
        mx, my = pygame.mouse.get_pos()
        if mx > 1120 and my < 60:
            breakplay()


def rect_get(type1, mouse_x, mouse_y):
    coord = dict_location[type1]
    rect = pygame.Rect(coord)
    return rect.collidepoint(mouse_x, mouse_y)


def dict_init():
    dict_main = {
        "primogem": 6480,
        "jiu_chan_ball": 648,
        "xing_chen": 0,
        "xing_hui": 0,
        "orange_character_next": 0,
        "purple_character_next": 0,
        "orange_askew_character": 0,
        "purple_askew_character": 0
    }
    return dict_main


def dict_init2():
    dict_main = {}
    for keys in dict_id:
        dict_main[keys] = 0
    return dict_main


def chen_hui(xing_chen, dict_data1, font_20):
    xing_hui_num = font_20.render(str(dict_data1["xing_hui"]), True, (255, 255, 255))
    xing_chen_num = font_20.render(str(dict_data1["xing_chen"]), True, (255, 255, 255))
    chen_hui_surface1 = pygame.surface.Surface(
        (30 + xing_hui_num.get_width() + xing_chen_num.get_width(), 20)).convert_alpha()
    chen_hui_surface1.fill((0, 0, 0, 0))
    chen_hui_surface1.blit(xing_hui_num, (0, 0))
    chen_hui_surface1.blit(xing_chen, (xing_hui_num.get_width() + 5, 0))
    chen_hui_surface1.blit(xing_chen_num, (xing_hui_num.get_width() + 30, 0))
    return chen_hui_surface1


def get_background(pic_list):
    back_png, wish_pic, back_png2, pic_wish_now, font_text_wish, chen_hui_surface, primogem_surface, jiu_chan_ball_surface = pic_list
    screen = pygame.surface.Surface(SCREEN_SIZE)
    screen.fill((55, 55, 55))
    screen.blit(back_png, (0, 0))
    screen.blit(wish_pic, get_center(SCREEN_SIZE, wish_pic.get_size()))
    screen.blit(back_png2, (0, 0))
    screen.blit(pic_wish_now, (get_xcenter(SCREEN_SIZE[0], pic_wish_now.get_width()), 32))
    screen.blit(chen_hui_surface, (68, 634))
    screen.blit(primogem_surface, (988, 24))
    screen.blit(jiu_chan_ball_surface, (1092, 22))
    screen.blit(surface_wish_list[0], (854, 672))
    screen.blit(surface_wish_list[1], (1100, 672))
    screen.blit(font_text_wish, (get_xcenter(SCREEN_SIZE[0], font_text_wish.get_width()), 48))
    pygame.display.flip()
    return screen


def load_dict(dict_data):
    with open('assets/anNvbg/data.json', 'w', encoding='utf-8') as file_data:
        file_data.write(json.dumps(dict_data, ensure_ascii=False))


def set_ball_surface(font_15, dict_data, ball_pic, ball: str):
    ball_surface = pygame.surface.Surface((80, 22)).convert_alpha()
    ball_surface.fill((0, 0, 0, 0))
    ball_surface.blit(pygame.transform.smoothscale(ball_pic, (20, 20)), (0, 0))
    ball_surface.blit(font_15.render(str(dict_data[ball]), True, (255, 255, 255)), (25, 2))
    return ball_surface


def set_pic(dict1: dict, name: str):

    wish_result_surface_main = pygame.surface.Surface(SCREEN_SIZE)
    wish_result_surface_main.blit(
        pygame.transform.smoothscale(pygame.image.load(f"assets/image/wish/wish_back.png"), SCREEN_SIZE), (0, 0))

    if name[1] in "05":
        wish_result_surface2 = pygame.image.load(f"assets/image/five_stars.png")
    elif name[1] == "4":
        wish_result_surface2 = pygame.image.load(f"assets/image/four_stars.png")
    else:
        wish_result_surface2 = pygame.image.load(f"assets/image/three_stars.png")

    border = set_border((512, 512))
    wish_result_surface_main.blit(border, get_center(SCREEN_SIZE, border.get_size()))
    wish_result_surface_main.blit(wish_result_surface2,
                                  (get_xcenter(SCREEN_SIZE[0], wish_result_surface2.get_width()), 424))
    wish_result_font1 = (pygame.font.Font('assets/hk4e_zh-cn.ttf', 96)
                         .render(dict1[name], True, (55, 55, 55)))
    wish_result_surface_main.blit(wish_result_font1, get_center(SCREEN_SIZE, wish_result_font1.get_size()))
    font_28 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 20)
    wish_result_surface_main.blit(font_28.render("跳过", True, (255, 255, 255)), (1140, 15))
    return wish_result_surface_main


def set_border(size: tuple):
    size = (size[0] * 3, size[1] * 3)
    left_up = pygame.image.load("assets/image/corner.png")
    right_up = pygame.transform.flip(left_up, True, False)
    left_down = pygame.image.load("assets/image/corner2.png")
    right_down = pygame.transform.flip(left_down, True, False)
    right = pygame.transform.smoothscale(pygame.image.load("assets/image/left.png"), (57, size[1] - 270))
    left = pygame.transform.flip(right, True, False)
    top = pygame.transform.smoothscale(pygame.image.load("assets/image/top.png"), (size[0] - 270, 36))
    bottom = pygame.transform.smoothscale(pygame.image.load("assets/image/bottom.png"), (size[0] - 270, 54))
    screen_main = pygame.surface.Surface(size)
    screen_main.fill((248, 243, 239))
    screen_main.blit(left_up, (0, 0))
    screen_main.blit(right_up, (size[0] - left_up.get_width(), 0))
    screen_main.blit(left_down, (0, size[1] - left_down.get_height()))
    screen_main.blit(right_down, (size[0] - right_down.get_width(), size[1] - right_down.get_height()))
    screen_main.blit(left, (0, 135))
    screen_main.blit(right, (size[0] - right.get_width(), 135))
    screen_main.blit(top, (135, 0))
    screen_main.blit(bottom, (135, size[1] - bottom.get_height()))
    screen_main = pygame.transform.smoothscale(screen_main, (size[0] / 3, size[1] / 3))
    return screen_main


def set_surface_wish():
    font_15 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 15)
    surface2 = pygame.image.load('assets/image/wish/jiu_chan_ball2.png')
    font_wish_n = font_15.render("x 1", True, (154, 149, 141))
    surface_wish2 = pygame.surface.Surface((80, 22)).convert_alpha()
    surface_wish2.fill((0, 0, 0, 0))
    surface_wish2.blit(surface2, (0, 3))
    surface_wish2.blit(font_wish_n, (21, 2))
    font_wish_n = font_15.render("x 10", True, (154, 149, 141))
    surface_wish3 = pygame.surface.Surface((80, 22)).convert_alpha()
    surface_wish3.fill((0, 0, 0, 0))
    surface_wish3.blit(surface2, (0, 3))
    surface_wish3.blit(font_wish_n, (21, 2))
    return surface_wish2, surface_wish3


pygame.init()
screen = pygame.display.set_mode(SCREEN_SIZE, vsync=True, flags=pygame.HWACCEL)
pygame.display.set_caption("万恶的点名器 1.0")
audio_click = pygame.mixer.Sound('assets/audio/click.mp3')
audio_close = pygame.mixer.Sound('assets/audio/close_win.mp3')
audio_get_wish = pygame.mixer.Sound('assets/audio/get_wish.mp3')
audio_open = pygame.mixer.Sound('assets/audio/open.mp3')
audio_wish = pygame.mixer.Sound('assets/audio/wish_button.mp3')

# Cursor
cursor = pygame.Surface((27, 27))
cur = pygame.image.load('assets/image/mouse.bmp')
cursor.blit(cur, (0, 0))
color = pygame.cursors.Cursor((0, 0), cursor)
pygame.mouse.set_cursor(color)

for event in pygame.event.get():
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
media_10orange = VideoFileClip('assets/video/10j.mp4')

for event in pygame.event.get():
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
media_1orange = VideoFileClip('assets/video/1j.mp4')
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
media_10purple = VideoFileClip('assets/video/10z.mp4')
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
media_1purple = VideoFileClip('assets/video/1z.mp4')
for event in pygame.event.get():
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit(0)
media_1blue = VideoFileClip('assets/video/1l.mp4')

if os.path.isfile(f'assets/anNvbg/data.json'):
    with open(f'assets/anNvbg/data.json', 'r', encoding='utf-8') as file_data:
        dict_data = json.load(file_data)
else:
    dict_data = dict_init()
if os.path.isfile(f'assets/anNvbg/aGlzdG9yeV9kYXRh'):
    with open(f'assets/anNvbg/aGlzdG9yeV9kYXRh', 'rb') as file_data:
        data = decode(file_data.read())
        history_data = deque(json.loads(data), maxlen=1000)
else:
    history_data = deque(maxlen=1000)

if os.path.isfile(f'assets/anNvbg/have_data.json'):
    with open(f'assets/anNvbg/have_data', 'rb') as file_data:
        have_data = json.loads(decode(file_data.read()))
else:
    have_data = dict_init2()

xing_chen = pygame.transform.smoothscale(pygame.image.load("assets/image/wish/dust.png"), (20, 20))
pic_jiu_chan_ball = pygame.image.load("assets/image/wish/jiu_chan_ball.png")
font_40 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 40)
font_20 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 20)
font_15 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 15)
chen_hui_surface = chen_hui(xing_chen, dict_data, font_20)
primogem_surface = font_15.render(str(dict_data["primogem"]), True, (255, 255, 255))
jiu_chan_ball_surface = set_ball_surface(font_15, dict_data, pic_jiu_chan_ball, "jiu_chan_ball")
wish_stage = 1
wish_times = 0

back_png = pygame.image.load('assets/image/wish/background_wish.png')
back_png = pygame.transform.smoothscale(back_png, SCREEN_SIZE)
back_png2 = pygame.image.load('assets/image/wish/background_wish2.png')
back_png2 = pygame.transform.smoothscale(back_png2, SCREEN_SIZE)
wish_selected = pygame.transform.smoothscale_by(pygame.image.load('assets/image/wish/pic_wish_selected.png'), 1.5)
wish_back = pygame.transform.smoothscale(pygame.image.load(f"assets/image/wish/wish_back.png"), SCREEN_SIZE)
font_14 = pygame.font.Font('assets/hk4e_zh-cn.ttf', 14)
user_want_font = pygame.font.Font('assets/hk4e_zh-cn.ttf', 18)
font_text_wish = font_20.render("抽人回答问题！", True, (55, 55, 55))

orange_list = list(filter(lambda key: key.startswith("c5") or key.startswith("c0"), dict_id))
purple_list = list(filter(lambda key: key.startswith("c4"), dict_id))
n_wish_list = []

n_wish_surface = pygame.surface.Surface((0, 0))
wish_pic = pygame.transform.smoothscale(pygame.image.load("assets/image/wish/0.png"), (926, 457))
surface_wish_list = set_surface_wish()
first_cycle = True
main_cycle = True
while first_cycle:
    back_local = False
    while main_cycle:
        screen.fill((55, 55, 55))
        screen.blit(back_png, (0, 0))
        screen.blit(wish_pic, get_center(SCREEN_SIZE, wish_pic.get_size()))
        screen.blit(back_png2, (0, 0))
        screen.blit(wish_selected, (get_xcenter(SCREEN_SIZE[0], wish_selected.get_width()), 32))
        screen.blit(chen_hui_surface, (68, 634))
        screen.blit(primogem_surface, (988, 24))
        screen.blit(jiu_chan_ball_surface, (1092, 22))
        screen.blit(surface_wish_list[0], (854, 672))
        screen.blit(surface_wish_list[1], (1100, 672))
        screen.blit(font_text_wish, (get_xcenter(SCREEN_SIZE[0], font_text_wish.get_width()), 48))
        pic_list = [back_png, wish_pic, back_png2, wish_selected, font_text_wish, chen_hui_surface, primogem_surface,
                    jiu_chan_ball_surface]
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.MOUSEBUTTONUP:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # wish ten
                if rect_get("wish_10", mouse_x, mouse_y):
                    audio_wish.play()
                    do_wish = True
                    if dict_data["jiu_chan_ball"] >= 10:
                        dict_data["jiu_chan_ball"] -= 10
                    else:
                        if ok_box(screen,
                                  f"纠缠之缘不足，是否使用*c228*157*33*{160 * (10 - dict_data['jiu_chan_ball'])}*c原石购买？",
                                  f"纠缠之缘不足", get_background(pic_list)):
                            if dict_data["primogem"] >= 160 * (10 - dict_data["jiu_chan_ball"]):
                                dict_data["primogem"] -= 160 * (10 - dict_data["jiu_chan_ball"])
                                dict_data["jiu_chan_ball"] = 0
                            else:
                                message_box(screen, "被派蒙吃了", "原石不足", get_background(pic_list))
                                do_wish = False
                        else:
                            do_wish = False
                    if do_wish:
                        wish_times = 10
                        main_cycle = False
                # wish single
                elif rect_get("wish_1", mouse_x, mouse_y):
                    audio_wish.play()
                    do_wish = True
                    if dict_data["jiu_chan_ball"] >= 1:
                        dict_data["jiu_chan_ball"] -= 1
                    else:
                        if ok_box(screen, "纠缠之缘不足，是否使用*c228*157*33*160*c原石购买？",
                                  "纠缠之缘不足", get_background(pic_list)):
                            if dict_data["primogem"] >= 160:
                                dict_data["primogem"] -= 160
                            else:
                                message_box(screen, "被派蒙吃了", "原石不足", get_background(pic_list))
                                do_wish = False
                        else:
                            do_wish = False
                    if do_wish:
                        wish_times = 1
                        main_cycle = False
                # history page
                elif rect_get("history", mouse_x, mouse_y):
                    audio_open.play()
                    history_img = pygame.transform.smoothscale(pygame.image.load("assets/image/wish/history.png"),
                                                               SCREEN_SIZE).convert_alpha()
                    history_type = pygame.image.load("assets/image/wish/history_type.png").convert_alpha()
                    history_stage = 1
                    history_surface_list = []
                    history_surface_list2 = []
                    history_num = len(history_data)
                    if len(history_data):
                        for history_times in range(len(history_data) // 5 + 1):
                            history_surface = pygame.surface.Surface((333, 240)).convert_alpha()
                            history_surface.fill((0, 0, 0, 0))
                            for history_times2 in range(5):
                                history_font_index = font_20.render(str(history_num), True, (55, 55, 55))
                                history_font_name = font_20.render(history_data[history_num - 1][0], True,
                                                                   (55, 55, 55))
                                if history_data[history_num - 1][1] == 5:
                                    history_font_level = font_20.render("五星", True, (228, 157, 53))
                                elif history_data[history_num - 1][1] == 4:
                                    history_font_level = font_20.render("四星", True, (155, 96, 222))
                                else:
                                    history_font_level = font_20.render("三星", True, (55, 55, 55))
                                history_surface.blit(history_font_index, (
                                    get_xcenter(92, history_font_index.get_width()), 42 * history_times2 + 50))
                                history_surface.blit(history_font_level,
                                                     (get_xcenter(236, history_font_level.get_width()),
                                                      42 * history_times2 + 50))
                                history_surface.blit(history_font_name,
                                                     (get_xcenter(520, history_font_name.get_width()),
                                                      42 * history_times2 + 50))
                                history_num -= 1
                                if history_num <= 0:
                                    break
                            history_surface_list2.append(history_surface)
                            if history_num <= 0:
                                break
                    history_surface_list.append(history_surface_list2)
                    page_history = 0
                    history_text5 = font_20.render("角色活动祈愿", True, (55, 55, 55))
                    if history_data:
                        history_page = font_15.render(
                            f"{page_history + 1} / {(len(history_data) - 1) // 10 + 1}",
                            True, (55, 55, 55))
                    else:
                        history_page = font_15.render("1 / 1", True, (55, 55, 55))
                    history_run = True
                    while history_run:
                        screen.blit(history_img, (0, 0))
                        if len(history_surface_list[history_stage - 1]) > page_history * 2:
                            screen.blit(history_surface_list[history_stage - 1][page_history * 2], (215, 300))
                        if len(history_surface_list[history_stage - 1]) > page_history * 2 + 1:
                            screen.blit(history_surface_list[history_stage - 1][page_history * 2 + 1], (688, 300))
                        screen.blit(history_text5, (488, 192))
                        screen.blit(history_page, (get_xcenter(SCREEN_SIZE[0], history_page.get_width()), 576))
                        for event_h in pygame.event.get():
                            if event_h.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit(0)
                            elif event_h.type == pygame.MOUSEBUTTONUP:
                                mhx, mhy = pygame.mouse.get_pos()
                                if rect_get("history_left", mhx, mhy) and page_history > 0:
                                    audio_click.play()
                                    page_history -= 1
                                    history_page = font_15.render(
                                        f"{page_history + 1} / {(len(history_data) - 1) // 10 + 1}",
                                        True, (55, 55, 55))
                                elif rect_get("history_right", mhx, mhy) and page_history + 1 < (
                                        len(history_data) - 1) // 10 + 1:
                                    audio_click.play()
                                    page_history += 1
                                    history_page = font_15.render(
                                        f"{page_history + 1} / {(len(history_data) - 1) // 10 + 1}",
                                        True, (55, 55, 55))
                                elif rect_get("history_change", mhx, mhy):
                                    audio_click.play()
                                    history_type_run = True
                                    while history_type_run:
                                        screen.blit(history_img, (0, 0))
                                        if len(history_surface_list[history_stage - 1]) > page_history * 2:
                                            screen.blit(history_surface_list[history_stage - 1][page_history * 2],
                                                        (215, 300))
                                        if len(history_surface_list[history_stage - 1]) > page_history * 2 + 1:
                                            screen.blit(
                                                history_surface_list[history_stage - 1][page_history * 2 + 1],
                                                (688, 300))
                                        screen.blit(history_text5, (488, 192))
                                        screen.blit(history_page, (640 - history_page.get_width() / 2, 576))
                                        screen.blit(history_type, (460, 224))
                                        for event_ht in pygame.event.get():
                                            if event_ht.type == pygame.QUIT:
                                                pygame.quit()
                                                sys.exit(0)
                                            elif event_ht.type == pygame.MOUSEBUTTONUP:
                                                audio_click.play()
                                                history_type_run = False
                                        pygame.display.flip()
                                elif rect_get("history_close", mhx, mhy):
                                    audio_close.play()
                                    history_run = False
                        pygame.display.flip()
                # quit program
                elif rect_get("close", mouse_x, mouse_y):
                    audio_click.play()
                    pygame.quit()
                    sys.exit()
                # get primogem
                elif rect_get("buy", mouse_x, mouse_y):
                    audio_click.play()
                    primogem = number_input(get_background(pic_list), screen, 5,
                                            "请输入原石数量", dict_data["primogem"])
                    if primogem != -1:
                        dict_data["primogem"] = primogem
                        load_dict(dict_data, )
                # get jiu_chan_ball
                elif rect_get("buy2", mouse_x, mouse_y):
                    audio_click.play()
                    primogem = number_input(get_background(pic_list), screen, 5,
                                            "请输入纠缠之缘数量", dict_data["jiu_chan_ball"])
                    if primogem != -1:
                        dict_data["jiu_chan_ball"] = primogem
                        load_dict(dict_data, )
                    load_dict(dict_data, )
                chen_hui_surface = chen_hui(xing_chen, dict_data, font_20)
                primogem_surface = font_15.render(str(dict_data["primogem"]), True, (255, 255, 255))
                jiu_chan_ball_surface = set_ball_surface(font_15, dict_data, pic_jiu_chan_ball, "jiu_chan_ball")
        pygame.display.flip()
    if back_local:
        continue

    # Start animation
    white_img = pygame.surface.Surface(SCREEN_SIZE)
    white_img.fill((255, 255, 255))
    for i in range(10):
        white_img.set_alpha(500 - 50 * i)
        screen.blit(white_img, (0, 0))
        pygame.display.flip()

    get_orange = False
    get_purple = False
    listing = []

    for wish_items in range(int(wish_times)):
        main_cycle = True
        if dict_data["orange_character_next"] <= 72:
            orange_chance = 6
        elif dict_data["orange_character_next"] <= 88:
            orange_chance = 6 + (dict_data["orange_character_next"] - 72) * 60
        else:
            orange_chance = 1000
        orange_random1 = random.randint(1, 1000)
        if orange_random1 <= orange_chance:
            get_orange = True
            if dict_data["orange_askew_character"] >= 1:  # 上次已歪，大保底
                listing.append(orange_list[0])
                dict_data["orange_askew_character"] = 0
            else:
                orange_askew_bool = random.randint(2, 3)
                if orange_askew_bool <= 2:  # 歪了
                    dict_data["orange_askew_character"] += 1
                    listing.append(f"c001")
                else:  # 没歪
                    listing.append(orange_list[0])
                    dict_data["orange_askew_character"] = 0
            dict_data["orange_character_next"] = 0
        else:
            dict_data["orange_character_next"] += 1
            if dict_data["purple_character_next"] <= 7:
                purple_random1 = 51
            elif dict_data["purple_character_next"] == 8:
                purple_random1 = 561
            else:
                purple_random1 = 1000
            v = random.randint(1, 1000)
            if v <= purple_random1:  # 获取四星
                dict_data["xing_hui"] += 2
                get_purple = True
                if dict_data["purple_askew_character"] >= 1:
                    dict_data["purple_askew_character"] = 0
                    purple_get = random.randint(0, 2)
                    listing.append(purple_list[purple_get])
                else:
                    kk = random.randint(0, 1)
                    if kk:  # 四星UP
                        dict_data["purple_askew_character"] = 0
                        purple_get = random.randint(0, 2)
                        listing.append(purple_list[purple_get])
                    else:  # 四星歪
                        dict_data["purple_askew_character"] += 1
                        purple_id = random.randint(1, len(purple_list))
                        purple_id = str(purple_id).zfill(2)
                        listing.append(f"c4{purple_id}")
                dict_data["purple_character_next"] = 0
            else:  # 三星
                dict_data["purple_character_next"] += 1
                three_star_id = random.randint(1, 38)
                three_star_id = str(three_star_id).zfill(2)
                listing.append(f"c3{three_star_id}")
        try:
            have_data[listing[-1]] += 1
        except KeyError:
            have_data[listing[-1]] = 1

        if listing[-1].startswith("c5") or listing[-1].startswith("c0"):
            level = 5
            if have_data[listing[-1]] == 1:
                pass
            elif have_data[listing[-1]] >= 7:
                dict_data["xing_hui"] += 25
            else:
                dict_data["xing_hui"] += 10
        elif listing[-1].startswith("c4"):
            level = 4
            if have_data[listing[-1]] == 1:
                pass
            elif have_data[listing[-1]] >= 7:
                dict_data["xing_hui"] += 5
            else:
                dict_data["xing_hui"] += 2
        else:
            level = 3
            dict_data["xing_chen"] += 15
        history_data.append([dict_id[listing[-1]], level])

    with open(f'assets/anNvbg/aGlzdG9yeV9kYXRh', 'wb') as file_data:
        file_data.write(encode(json.dumps(list(history_data), ensure_ascii=False)))
    with open(f'assets/anNvbg/have_data', 'wb') as file_data:
        file_data.write(encode(json.dumps(have_data, ensure_ascii=False)))

    skip = False
    if get_orange:
        if wish_times == 10:
            skip = preview(media_10orange, eventa=aff)
        if wish_times == 1:
            skip = preview(media_1orange, eventa=aff)
    else:
        if get_purple:
            if wish_times == 10:
                skip = preview(media_10purple, eventa=aff)
            if wish_times == 1:
                skip = preview(media_1purple, eventa=aff)
        else:
            skip = preview(media_1blue, eventa=aff)
    surface_wish = pygame.surface.Surface(SCREEN_SIZE)
    surface_wish.blit(wish_back, (0, 0))
    if wish_times == 10:
        for i in listing:
            if not skip:
                surface_wish1 = set_pic(dict_id, i)
                wish_run = True
                audio_get_wish.play()
                while wish_run:
                    screen.blit(surface_wish1, (0, 0))
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit(0)
                        elif event.type == pygame.MOUSEBUTTONUP:
                            audio_click.play()
                            wish_run = False
                            mx, my = pygame.mouse.get_pos()
                            if mx > 1130 and my < 45:
                                skip = True
                    pygame.display.flip()
        screen.fill((55, 55, 55))
        image_list6 = []
        orange_list1 = []
        for index in listing:
            text1_list = []
            surface_unknown_num = 0
            for items in dict_id[index]:
                text1_list.append(font_40.render(items, True, (255, 255, 255)))
                surface_unknown_num += font_40.render(items, True, (255, 255, 255)).get_height()
            surface_unknown = pygame.surface.Surface((40, surface_unknown_num)).convert_alpha()
            surface_unknown.fill((0, 0, 0, 0))
            surface_unknown_num = 0
            for items in text1_list:
                surface_unknown.blit(items, (0, surface_unknown_num))
                surface_unknown_num += items.get_height()
            if index[1] in "05":
                pic = pygame.image.load("assets/image/ls/1.png")
            elif index[1] == "4":
                pic = pygame.image.load("assets/image/ls/0.png")
            else:
                pic = pygame.image.load("assets/image/ls/2.png")
            pic = pygame.transform.smoothscale(pic, (99, 675))
            pic.blit(surface_unknown, (29, (675 - surface_unknown.get_height()) / 2))
            ax = pygame.surface.Surface((99, 675)).convert_alpha()
            ax.fill((0, 0, 0, 0))
            ax.blit(pygame.transform.smoothscale(pic, (99, 675)), (0, 0))
            if index[1] in "05":
                orange_list1.append(ax)
            elif index[1] == "3":
                image_list6.append(ax)
            else:
                image_list6.insert(0, ax)
            screen.fill((55, 55, 55))
        for j in orange_list1:
            image_list6.insert(0, j)
        num1 = 0
        image_list = [image_list6[0]]
        number1 = 41
        for k in range(9):
            for m in range(10, 1, -1):
                screen.fill((55, 55, 55))
                screen.blit(wish_back, (0, 0))
                for n in range(len(image_list)):
                    screen.blit(image_list[n], (105 + 99 * n + number1 ** 2 / 10, 0))
                time.sleep(0.001)
                screen.blit(image_list6[k + 1], (204 + 5 * m + num1 + number1 ** 2 / 10 - 10, 0))
                pygame.display.flip()
                number1 -= 0.5
            image_list.append(image_list6[k + 1])
            num1 += 99
        for i in range(10):
            surface_wish.blit(image_list6[i], (105 + 99 * i, 0))
    elif wish_times == 1:
        audio_get_wish.play()
        surface_wish = set_pic(dict_id, listing[0])
    flags = True
    while flags:
        screen.fill((55, 55, 55))
        screen.blit(wish_back, (0, 0))
        screen.blit(surface_wish, (0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.MOUSEBUTTONUP:
                audio_click.play()
                flags = False
        pygame.display.flip()
    chen_hui_surface = chen_hui(xing_chen, dict_data, font_20)
    primogem_surface = font_15.render(str(dict_data["primogem"]), True, (255, 255, 255))
    jiu_chan_ball_surface = set_ball_surface(font_15, dict_data, pic_jiu_chan_ball, "jiu_chan_ball")
    load_dict(dict_data)
