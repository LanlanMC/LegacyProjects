import os
import sys
import tkinter as tk
from time import process_time
from tkinter import filedialog

import numpy as np
import pygame

import load_audio

SIZE = (720, 720)
DOT_COLOR = (0, 255, 0)
GRID_COLOR = (40, 40, 0)
BG_COLOR = (16, 16, 16)
READ_TIME = 20  # in milliseconds

if os.name == "nt":
    from ctypes import windll

    if hasattr(windll, "shcore"):
        windll.shcore.SetProcessDpiAwareness(1)

# Check the audio file
if len(sys.argv) == 2 and sys.argv[1]:
    audio_file = sys.argv[1]
    if os.path.isdir(audio_file):
        raise IsADirectoryError("Audio file should not be a directory.")
    elif not os.path.exists(audio_file):
        raise FileNotFoundError(f'"{audio_file}" does not exist. Please check if the path is correct and add'
                                f'necessary quotation marks to the path if the path contains spaces.')
else:
    tk = tk.Tk()
    tk.geometry("1x1+16384+16384")
    audio_file = filedialog.askopenfilename(
        filetypes=(("MP3 File", ".mp3"), ("Wave File", ".wav"), ("MPEG File", ".mpeg"), ("FLAC File", ".flac"),
                   ("OGG Vorbis File", ".ogg"), ("WAV File", ".wav"), ("AIFF File", ".aiff"), ("AU File", ".au"),
                   ("AIF File", ".aif"), ("RA File", ".ra"), ("Raw PCM", ".raw"), ("M4A File", ".m4a"),
                   ("M4B File", ".m4b"), ("M4P File", ".m4p"), ("M4V File", ".m4v"), ("MP4 File", ".mp4"),
                   ("MPG File", ".mpg"), ("All Files", "*.*"),))
    if not audio_file:
        exit()

info = load_audio.get_audio_info(audio_file)
audio = load_audio.read_audio(info)
sr = info["sample_rate"]

# Transform audio into coordinates
print("Transforming audio...", end="")
begin = process_time()
audio.T[0] = -audio.T[0] * SIZE[0] / 2 + SIZE[0] / 2
audio.T[1] = audio.T[1] * SIZE[1] / 2 + SIZE[1] / 2
audio = audio.astype(np.int32)
print(f"Done in {process_time() - begin:.3f} s")

# Initialize the window
pygame.init()
screen = pygame.display.set_mode(SIZE)
pygame.display.set_caption("Oscilloscope", "示波器")

# Draw grid
print("Generate grid")
grid = pygame.Surface(SIZE)
grid.fill(BG_COLOR)
for horizontal in range(10):
    pygame.draw.line(grid, GRID_COLOR, (horizontal * SIZE[0] / 10, 0), (horizontal * SIZE[0] / 10, SIZE[0]))
for vertical in range(10):
    pygame.draw.line(grid, GRID_COLOR, (0, vertical * SIZE[1] / 10), (SIZE[0], vertical * SIZE[1] / 10))
pygame.draw.line(grid, GRID_COLOR, (SIZE[0] / 2, 0), (SIZE[0] / 2, SIZE[0]), 3)
pygame.draw.line(grid, GRID_COLOR, (0, SIZE[1] / 2), (SIZE[0], SIZE[1] / 2), 3)
for horizontal in range(100):
    pygame.draw.line(grid, GRID_COLOR, (horizontal * SIZE[0] / 100, SIZE[1] / 2 - 3),
                     (horizontal * SIZE[0] / 100, SIZE[1] / 2 + 3))
for vertical in range(100):
    pygame.draw.line(grid, GRID_COLOR, (SIZE[0] / 2 - 3, vertical * SIZE[1] / 100),
                     (SIZE[0] / 2 + 3, vertical * SIZE[1] / 100))
grid = pygame.surfarray.pixels2d(grid)

# Play the music
pygame.mixer.music.load(audio_file)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(loops=1)

READ_LENGTH = int(READ_TIME / 1000 * sr)  # Calculate how many samples should be shown once

print("READY")
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    pygame.surfarray.blit_array(screen, grid)

    current_progress = int(pygame.mixer_music.get_pos() / 1000 * sr)
    frames = audio[current_progress - READ_LENGTH:current_progress]
    for frame in frames:
        screen.set_at(frame, DOT_COLOR)

    pygame.display.flip()
