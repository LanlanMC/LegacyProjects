"""Stores settings for CPS Test"""
from sys import argv

# main.py settings
if "--no-effects" in argv:
    print("已禁用点击效果")
    no_effects = True
else:
    no_effects = False
if "-t" in argv:
    index = argv.index("-t")
    try:
        test_time = float(argv[index+1])
    except (IndexError, ValueError):
        print("错误的参数")
        exit(1)
    print(test_time.__repr__())
else:
    test_time = 1
del argv
click_area_size = (768, 540)
click_area_color = '#007400'

retry_button_size = (220, 84)
retry_button_color = '#0067C0'
retry_button_hover = '#1C79CA'
retry_button_pressed = '#3487CF'

window_size = (1242, 768)

default_f3 = False
use_hwaccel = True
vsync = False
antialiasing = True

# effects.py settings
effect_color = "#F0F3F9"
effect_point_color = '#DB5C5C'
