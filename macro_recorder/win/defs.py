"""Structures et constantes Win32.

Types à taille fixe (et non wintypes) : la disposition mémoire reste vérifiable hors Windows.
"""
from __future__ import annotations

import ctypes as C

DWORD, LONG, WORD, BOOL = C.c_uint32, C.c_int32, C.c_uint16, C.c_int32
HANDLE, WPARAM, LPARAM = C.c_void_p, C.c_size_t, C.c_ssize_t


class POINT(C.Structure):
    _fields_ = [("x", LONG), ("y", LONG)]


class RECT(C.Structure):
    _fields_ = [("left", LONG), ("top", LONG), ("right", LONG), ("bottom", LONG)]


class MSG(C.Structure):
    _fields_ = [("hwnd", HANDLE), ("message", DWORD), ("wParam", WPARAM), ("lParam", LPARAM),
                ("time", DWORD), ("pt", POINT)]


class KBDLLHOOKSTRUCT(C.Structure):
    _fields_ = [("vkCode", DWORD), ("scanCode", DWORD), ("flags", DWORD), ("time", DWORD),
                ("dwExtraInfo", C.c_size_t)]


class MSLLHOOKSTRUCT(C.Structure):
    _fields_ = [("pt", POINT), ("mouseData", DWORD), ("flags", DWORD), ("time", DWORD),
                ("dwExtraInfo", C.c_size_t)]


class MOUSEINPUT(C.Structure):
    _fields_ = [("dx", LONG), ("dy", LONG), ("mouseData", DWORD), ("dwFlags", DWORD),
                ("time", DWORD), ("dwExtraInfo", C.c_size_t)]


class KEYBDINPUT(C.Structure):
    _fields_ = [("wVk", WORD), ("wScan", WORD), ("dwFlags", DWORD), ("time", DWORD),
                ("dwExtraInfo", C.c_size_t)]


class _INPUTUNION(C.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]


class INPUT(C.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", DWORD), ("u", _INPUTUNION)]


class RAWINPUTDEVICE(C.Structure):
    _fields_ = [("usUsagePage", WORD), ("usUsage", WORD), ("dwFlags", DWORD), ("hwndTarget", HANDLE)]


class RAWINPUTHEADER(C.Structure):
    _fields_ = [("dwType", DWORD), ("dwSize", DWORD), ("hDevice", HANDLE), ("wParam", WPARAM)]


class RAWMOUSE(C.Structure):
    _fields_ = [("usFlags", WORD), ("ulButtons", DWORD), ("ulRawButtons", DWORD),
                ("lLastX", LONG), ("lLastY", LONG), ("ulExtraInformation", DWORD)]


class RAWINPUT(C.Structure):
    _fields_ = [("header", RAWINPUTHEADER), ("mouse", RAWMOUSE)]


WH_KEYBOARD_LL, WH_MOUSE_LL = 13, 14
WM_QUIT, WM_INPUT = 0x0012, 0x00FF
WM_KEYDOWN, WM_SYSKEYDOWN = 0x0100, 0x0104
WM_MOUSEMOVE = 0x0200
BUTTON_MESSAGES = {0x201: ("left", True), 0x202: ("left", False),
                   0x204: ("right", True), 0x205: ("right", False),
                   0x207: ("middle", True), 0x208: ("middle", False)}
WM_XBUTTONDOWN, WM_XBUTTONUP = 0x20B, 0x20C
WM_MOUSEWHEEL, WM_MOUSEHWHEEL = 0x20A, 0x20E
LLKHF_EXTENDED = 0x01

INPUT_MOUSE, INPUT_KEYBOARD = 0, 1
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE = 0x1, 0x2, 0x8
MOUSEEVENTF_MOVE, MOUSEEVENTF_ABSOLUTE, MOUSEEVENTF_VIRTUALDESK = 0x1, 0x8000, 0x4000
BUTTON_FLAGS = {"left": (0x2, 0x4, 0), "right": (0x8, 0x10, 0), "middle": (0x20, 0x40, 0),
                "x1": (0x80, 0x100, 1), "x2": (0x80, 0x100, 2)}
MOUSEEVENTF_WHEEL, MOUSEEVENTF_HWHEEL = 0x800, 0x1000
SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN = 76, 77, 78, 79

# Signature de nos propres événements injectés : le hook les laisse passer sans les traiter.
SIGNATURE = 0x4D524543


def normalize(value: int, origin: int, size: int) -> int:
    """Pixel -> coordonnée absolue 0..65535 ; Windows retombe exactement sur le pixel."""
    offset = max(0, min(size - 1, value - origin))
    return (offset * 65536 + size - 1) // size
