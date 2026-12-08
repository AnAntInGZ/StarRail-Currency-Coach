"""只截取前台游戏客户区，不向游戏发送输入。"""

import ctypes
import sys
from ctypes import wintypes


def enable_dpi():
    if sys.platform == "win32":
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))


def capture_game():
    if sys.platform != "win32":
        raise RuntimeError("实时采集仅支持 Windows；当前系统请使用截图模式")
    import mss
    from PIL import Image
    user = ctypes.windll.user32
    user.GetForegroundWindow.restype = wintypes.HWND
    user.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
    hwnd = user.GetForegroundWindow()
    title = ctypes.create_unicode_buffer(512)
    user.GetWindowTextW(hwnd, title, len(title))
    if title.value != "崩坏：星穹铁道":
        raise RuntimeError("等待游戏位于前台（窗口标题：崩坏：星穹铁道）")
    rect, point = wintypes.RECT(), wintypes.POINT(0, 0)
    if not user.GetClientRect(hwnd, ctypes.byref(rect)) or not user.ClientToScreen(hwnd, ctypes.byref(point)):
        raise RuntimeError("无法读取游戏客户区")
    width, height = rect.right, rect.bottom
    if width != 1920 or height != 1080:
        raise RuntimeError(f"游戏客户区为 {width}×{height}，原型要求 1920×1080")
    with mss.mss() as screen:
        shot = screen.grab({"left": point.x, "top": point.y, "width": width, "height": height})
        return Image.frombytes("RGB", shot.size, shot.rgb)


def exclude_overlay(window_id):
    if sys.platform != "win32":
        return True
    function = ctypes.windll.user32.SetWindowDisplayAffinity
    function.argtypes = [wintypes.HWND, wintypes.DWORD]
    function.restype = wintypes.BOOL
    return bool(function(window_id, 0x11))
