import animations


def test():
    import pygame
    from button import Button

    pygame.init()

    window = pygame.display.set_mode((1242, 768), pygame.HWACCEL)
    pygame.display.set_caption("Test")
    button = Button(window, "#0067C0", size=(220, 84), text='Test Button', pos=(170, 342),
                    font_args={'size': 32, "color": "#FFFFFF", "bold": True, "italic": False})

    while True:
        window.fill('#000000')
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONUP and button.collidepoint(pygame.mouse.get_pos()):
                button.animation = animations.Bezier(170, 500, 1000,
                                                     (0.4, 1.25, 0.9, 0.5))

        if button.animation is not None and button.animation.t >= button.animation.d:
            button.animation = None

        button.render('updatein')
        pygame.display.flip()


def perf_analyze():
    animation = animations.Bezier(170, 500, 1000, (0.4, 1.25, 0.9, 0.5))
    counter = 0
    while animation.t <= animation.d:
        animation.updatein()
        counter += 1
    print(f"Animated {counter} times in {animation.d}s")


if __name__ == "__main__":
    if input("Test?"):
        test()
    else:
        perf_analyze()
