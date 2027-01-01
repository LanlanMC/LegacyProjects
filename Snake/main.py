"""Snake Game"""
import random
import time

import pygame
from numpy import linspace

pygame.init()

BOARDER_SIZE = (640, 640)
SCREEN_SIZE = (1080, 720)
BLOCK_SIZE = (40, 40)
BOARDER_MARGIN = ((SCREEN_SIZE[0] - BOARDER_SIZE[0]) // 2, (SCREEN_SIZE[1] - BOARDER_SIZE[1]) // 2)

def gen_food():
    x_range = BOARDER_SIZE[0] // BLOCK_SIZE[0] - 1
    y_range = BOARDER_SIZE[1] // BLOCK_SIZE[1] - 1
    x = random.randint(0, x_range)
    y = random.randint(0, y_range)
    food = (BOARDER_MARGIN[0] + BLOCK_SIZE[0] * x, BOARDER_MARGIN[1] + BLOCK_SIZE[1] * y)
    if list(food) in body:
        return gen_food()
    return food


def move(do_pop: bool = True):
    match facing:
        case 0:
            if do_pop:
                body.pop()
            head = body[0][:]
            head[1] -= BLOCK_SIZE[1]
            if head[1] < BOARDER_MARGIN[1]:  # Touch upper bound
                head[1] = BOARDER_SIZE[1]
            body.insert(0, head)
        case 1:
            if do_pop:
                body.pop()
            head = body[0][:]
            head[0] += BLOCK_SIZE[0]
            if head[0] > (BOARDER_MARGIN[0] + BOARDER_SIZE[0] - BLOCK_SIZE[0]):  # Touch right bound
                head[0] = BOARDER_MARGIN[0]
            body.insert(0, head)
        case 2:
            if do_pop:
                body.pop()
            head = body[0][:]
            head[1] += BLOCK_SIZE[1]
            if head[1] >= (BOARDER_MARGIN[1] + BOARDER_SIZE[1]):  # Touch upper bound
                head[1] = BOARDER_MARGIN[1]
            body.insert(0, head)
        case 3:
            if do_pop:
                body.pop()
            head = body[0][:]
            head[0] -= BLOCK_SIZE[0]
            if head[0] < BOARDER_MARGIN[0]:  # Touch right bound
                head[0] = BOARDER_MARGIN[0] + BOARDER_SIZE[0] - BLOCK_SIZE[0]
            body.insert(0, head)


# image = pygame.image.load("generic.cur")
# cursor = pygame.cursors.Cursor(
#     (image.get_width() // 2, image.get_height() // 2), image
# )
# pygame.mouse.set_cursor(cursor)

# state 0: Begin, not started; state 1: Running; state 2: Game Over
state = 0
window = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption("Snake Game")

font = pygame.font.Font('ys.ttf', 24)
fps_font = pygame.font.Font('JetBrainsMono.ttf', 16)

clock = pygame.time.Clock()
fps = 0
f3 = False
direction_checked = False

# Player
facing = 0  # 0 Up, 1 Right, 2 Down, 3 Left

body = [[540, 280], [540, 320], [540, 360]]
head = body[0]

# Game
food = gen_food()

# Images
begin_button_active = pygame.image.load('begin_button_active.png').convert()
begin_button_inactive = pygame.image.load('begin_button_inactive.png').convert()
begin_bg = pygame.image.load('begin_bg.png').convert()

begin_button_rect = begin_button_inactive.get_rect()
begin_button_rect.move_ip(window.get_rect().centerx - begin_button_rect.centerx,
                          window.get_rect().centery - begin_button_rect.centery)
begin_button_state = 0

window.blit(begin_bg, (0, 0))

while True:
    tick_start = time.time()
    match state:
        case 0:
            # =========Check Events===========
            for event in pygame.event.get():
                match event.type:
                    case pygame.MOUSEMOTION:
                        mouse_pos = pygame.mouse.get_pos()
                        if begin_button_rect.collidepoint(mouse_pos):
                            begin_button_state = 1
                        else:
                            begin_button_state = 0
                    case pygame.MOUSEBUTTONUP:
                        mouse_pos = pygame.mouse.get_pos()
                        if begin_button_rect.collidepoint(mouse_pos):
                            state = 1
                    case pygame.KEYDOWN:
                        match event.key:
                            case pygame.K_ESCAPE:
                                exit()
                    case pygame.KEYUP:
                        match event.key:
                            case pygame.K_F3:
                                f3 = not f3
                if event.type == pygame.QUIT:
                    exit()

            if f3:
                try:
                    tick_used = time.time() - tick_start
                except NameError:
                    pass

            # ============Render==============
            window.blit(begin_bg, (0, 0))
            if begin_button_state:
                window.blit(begin_button_active, (begin_button_rect.centerx - begin_button_rect.w // 2,
                                                  begin_button_rect.centery - begin_button_rect.h // 2))
            else:
                window.blit(begin_button_inactive, (begin_button_rect.centerx - begin_button_rect.w // 2,
                                                    begin_button_rect.centery - begin_button_rect.h // 2))
            if f3:
                fps = clock.get_fps()
                font_img = fps_font.render(f'{fps:.2f} FPS', True, (225, 225, 225))
                window.blit(font_img, (0, 0))
        case 1:
            # =========Check Events===========
            for event in pygame.event.get():
                match event.type:
                    case pygame.KEYDOWN:
                        match event.key:
                            case pygame.K_ESCAPE:
                                exit()
                            # I use direction_checked is because a BUG that you press two keys
                            # very fast and the snake's direction can just flip
                            case pygame.K_w if facing != 2 and not direction_checked:
                                facing = 0
                                direction_checked = True
                            case pygame.K_a if facing != 1 and not direction_checked:
                                facing = 3
                                direction_checked = True
                            case pygame.K_s if facing != 0 and not direction_checked:
                                facing = 2
                                direction_checked = True
                            case pygame.K_d if facing != 3 and not direction_checked:
                                facing = 1
                                direction_checked = True
                    case pygame.KEYUP:
                        match event.key:
                            case pygame.K_F3:
                                f3 = not f3
                if event.type == pygame.QUIT:
                    exit()

            direction_checked = False

            if tuple(head) == food:
                move(do_pop=False)
                food = gen_food()
            else:
                move()
            head = body[0]

            # ========Check Touch Body========
            # if head in body[1:]:
            #     state = 2

            tick_used = time.time() - tick_start

            # ============Render=============
            window.fill((255, 255, 255))
            # Draw boarder
            pygame.draw.rect(window, (0, 0, 0), BOARDER_MARGIN + BOARDER_SIZE, width=2, border_radius=2)

            # render food
            pygame.draw.rect(window, (0, 0, 200), food + tuple(BLOCK_SIZE), width=0)

            colors = linspace(255, 100, len(body)-1)
            for i, part in enumerate(body[1:]):  # Render body
                pygame.draw.rect(window, (0, colors[i], 0), part + list(BLOCK_SIZE))
            pygame.draw.rect(window, (200, 0, 0), body[0] + list(BLOCK_SIZE))  # Head is rendered red

            length_img = font.render(f"长度: {len(body)}", True, (20, 20, 20))
            window.blit(length_img, (BOARDER_MARGIN[0] + BOARDER_SIZE[0], 0))
            clock.tick(10)
            if f3:
                fps = clock.get_fps()
                tps = 1 / tick_used if tick_used else 1000
                font_img = fps_font.render(f'{fps:.2f} FPS | {tps:.2f} TPS', True, (20, 20, 20))
                window.blit(font_img, (0, 0))
        case 2:
            pass
        case _ as default:
            raise RuntimeError(f"Invalid game state {default}")

    # =======Global Field=======
    # print(f"State: {state}, Begin button state: {begin_button_state}", end='\r')
    pygame.display.flip()
    clock.tick(240)
