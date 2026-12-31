"""Chargement des fonctions Win32 avec leurs signatures (Windows uniquement)."""
from __future__ import annotations

import ctypes as C

from .defs import BOOL, DWORD, HANDLE, INPUT, LONG, LPARAM, MSG, POINT, RAWINPUTDEVICE, RECT, WPARAM

user32 = C.WinDLL("user32", use_last_error=True)
kernel32 = C.WinDLL("kernel32", use_last_error=True)
gdi32 = C.WinDLL("gdi32", use_last_error=True)

HOOKPROC = C.WINFUNCTYPE(LPARAM, C.c_int, WPARAM, LPARAM)


def _sig(dll, name, restype, *argtypes):
    function = getattr(dll, name)
    function.restype, function.argtypes = restype, argtypes


_sig(user32, "SetWindowsHookExW", HANDLE, C.c_int, HOOKPROC, HANDLE, DWORD)
_sig(user32, "UnhookWindowsHookEx", BOOL, HANDLE)
_sig(user32, "CallNextHookEx", LPARAM, HANDLE, C.c_int, WPARAM, LPARAM)
_sig(user32, "GetMessageW", BOOL, C.POINTER(MSG), HANDLE, C.c_uint, C.c_uint)
_sig(user32, "PeekMessageW", BOOL, C.POINTER(MSG), HANDLE, C.c_uint, C.c_uint, C.c_uint)
_sig(user32, "DispatchMessageW", LPARAM, C.POINTER(MSG))
_sig(user32, "PostThreadMessageW", BOOL, DWORD, C.c_uint, WPARAM, LPARAM)
_sig(user32, "CreateWindowExW", HANDLE, DWORD, C.c_wchar_p, C.c_wchar_p, DWORD, C.c_int,
     C.c_int, C.c_int, C.c_int, HANDLE, HANDLE, HANDLE, C.c_void_p)
_sig(user32, "DestroyWindow", BOOL, HANDLE)
_sig(user32, "RegisterRawInputDevices", BOOL, C.POINTER(RAWINPUTDEVICE), C.c_uint, C.c_uint)
_sig(user32, "GetRawInputData", C.c_uint, HANDLE, C.c_uint, C.c_void_p, C.POINTER(C.c_uint), C.c_uint)
_sig(user32, "SendInput", C.c_uint, C.c_uint, C.POINTER(INPUT), C.c_int)
_sig(user32, "GetSystemMetrics", C.c_int, C.c_int)
_sig(user32, "GetAsyncKeyState", C.c_int16, C.c_int)
_sig(user32, "MapVirtualKeyW", C.c_uint, C.c_uint, C.c_uint)
_sig(user32, "GetKeyNameTextW", C.c_int, LONG, C.c_wchar_p, C.c_int)
_sig(user32, "GetForegroundWindow", HANDLE)
_sig(user32, "SetForegroundWindow", BOOL, HANDLE)
_sig(user32, "WindowFromPoint", HANDLE, POINT)
_sig(user32, "GetWindowThreadProcessId", DWORD, HANDLE, C.POINTER(DWORD))
_sig(user32, "IsWindowVisible", BOOL, HANDLE)
_sig(user32, "IsIconic", BOOL, HANDLE)
_sig(user32, "GetClientRect", BOOL, HANDLE, C.POINTER(RECT))
_sig(user32, "ClientToScreen", BOOL, HANDLE, C.POINTER(POINT))
ENUMPROC = C.WINFUNCTYPE(BOOL, HANDLE, LPARAM)
_sig(user32, "EnumWindows", BOOL, ENUMPROC, LPARAM)
_sig(user32, "GetDC", HANDLE, HANDLE)
_sig(user32, "ReleaseDC", C.c_int, HANDLE, HANDLE)
_sig(user32, "GetCursorPos", BOOL, C.POINTER(POINT))
_sig(gdi32, "GetPixel", DWORD, HANDLE, C.c_int, C.c_int)
_sig(kernel32, "GetCurrentThreadId", DWORD)
_sig(kernel32, "GetModuleHandleW", HANDLE, C.c_wchar_p)
_sig(kernel32, "OpenProcess", HANDLE, DWORD, BOOL, DWORD)
_sig(kernel32, "CloseHandle", BOOL, HANDLE)
_sig(kernel32, "QueryFullProcessImageNameW", BOOL, HANDLE, DWORD, C.c_wchar_p, C.POINTER(DWORD))


def set_dpi_awareness() -> None:
    """Per-monitor v2 : toutes les coordonnées sont des pixels physiques."""
    try:
        user32.SetProcessDpiAwarenessContext.argtypes = [HANDLE]
        user32.SetProcessDpiAwarenessContext(C.c_void_p(-4))
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()
