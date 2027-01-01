# -*- coding: utf-8 -*-

def get_center(rect1: tuple, rect2: tuple) -> tuple:
    return (get_xcenter(rect1[0], rect2[0]),
            get_xcenter(rect1[1], rect2[1]))


def get_xcenter(x1: int, x2: int) -> int:
    return abs(x1 - x2) // 2


def encode(string: str) -> bytes:
    from base64 import b85encode

    shifted = ""
    for char in string:
        shifted += chr(16*(ord(char) + 256))
    return b85encode(shifted.encode("UTF-16"))

def decode(string: bytes) -> str:
    from base64 import b85decode

    shifted = ""
    for char in b85decode(string).decode("UTF-16"):
        shifted += chr(ord(char) // 16 - 256)
    return shifted

