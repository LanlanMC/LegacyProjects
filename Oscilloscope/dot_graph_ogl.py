import time
from ctypes import *
import tkinter as tk
from time import process_time
from tkinter import filedialog

import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from OpenGL.raw.WGL.EXT.swap_control import wglSwapIntervalEXT

import load_audio


if hasattr(windll, "shcore"):
    windll.shcore.SetProcessDpiAwareness(1)

SIZE = (720, 720)
BG_COLOR = (16, 16, 16)
GRID_COLOR = (40, 40, 0)
DOT_COLOR = (0, 255, 0)
READ_TIME = 15  # in milliseconds


class DotGraph:
    def __init__(self, file):
        self.audio_info = load_audio.get_audio_info(file)
        self.audio = load_audio.read_audio(self.audio_info).astype(np.float32)
        self.sr = self.audio_info["sample_rate"]
        self.transform_audio()
        self.read_length = int(READ_TIME / 1000 * self.sr)  # Calculate how many samples should be shown once

        self.init_ogl()

        self.frame_count = 0
        self.last_time = time.time()
        self.fps = 0

    def init_ogl(self):
        glutInit()
        glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
        glutInitWindowSize(*SIZE)
        glutCreateWindow(b"Oscilloscope")
        glutDisplayFunc(self.render)
        glutIdleFunc(self.render)

        wglSwapIntervalEXT(0)

        gluOrtho2D(-1.0, 1.0, -1.0, 1.0)

    def transform_audio(self):
        """Transform audio into coordinates"""
        print("Transforming audio...", end="")
        begin = process_time()
        self.audio.T[0] = -self.audio.T[0]
        self.audio.T[1] = -self.audio.T[1]
        print(f"Done in {process_time() - begin:.3f} s")

    def render(self):
        current_time = time.time()
        self.frame_count += 1
        elapsed_time = current_time - self.last_time
        if elapsed_time > 0.1:
            self.fps = self.frame_count / elapsed_time
            self.frame_count = 0
            self.last_time = current_time
            print(f"FPS: {self.fps:.2f}", end="\r")

        # Render the background
        glLineWidth(2)
        glClearColor(BG_COLOR[0] / 256, BG_COLOR[1] / 256, BG_COLOR[2] / 256, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)
        glColor3f(GRID_COLOR[0] / 256, GRID_COLOR[1] / 256, GRID_COLOR[2] / 256)

        for horizontal in range(-10, 10, 2):
            glBegin(GL_LINES)
            glVertex2f(horizontal / 10.0, -1)
            glVertex2f(horizontal / 10.0, 1)
            glEnd()
        for vertical in range(-10, 10, 2):
            glBegin(GL_LINES)
            glVertex2f(-1, vertical / 10.0)
            glVertex2f(1, vertical / 10.0)
            glEnd()

        glLineWidth(4)
        glBegin(GL_LINES)
        glVertex2f(0, -1)
        glVertex2f(0, 1)
        glEnd()
        glBegin(GL_LINES)
        glVertex2f(-1, 0)
        glVertex2f(1, 0)
        glEnd()

        #
        # Render the dots
        #
        glColor3f(DOT_COLOR[0] / 256, DOT_COLOR[1] / 256, DOT_COLOR[2] / 256)
        current_progress = int(mixer_music.get_pos() / 1000 * self.sr)
        frames: np.ndarray = self.audio[current_progress - self.read_length:current_progress]

        # glLineWidth(1)
        # glBegin(GL_LINE_STRIP)
        glBegin(GL_POINTS)
        for frame in frames:
            glVertex2f(*frame)
        glEnd()

        glutSwapBuffers()


if __name__ == '__main__':
    import cProfile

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

    DotGraph(file=audio_file)
    # Play the music
    from pygame import mixer, mixer_music
    mixer.init()
    mixer.music.load(audio_file)
    mixer.music.set_volume(0.5)
    mixer.music.play(loops=1)

    glutMainLoop()
