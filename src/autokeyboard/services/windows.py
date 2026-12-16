"""Windows x64 only. All global shortcuts belong to the UI thread."""
import ctypes as c
from dataclasses import dataclass
import os
from ctypes import wintypes as w
from autokeyboard.models.config import EMERGENCY

user = c.WinDLL("user32", use_last_error=True)


def bind(name, result, *args, lib=user):
    fn = getattr(lib, name)
    fn.argtypes = args
    fn.restype = result
    return fn


class Keyboard(c.Structure):
    _fields_ = [("vk", w.WORD), ("scan", w.WORD), ("flags", w.DWORD),
                ("time", w.DWORD), ("extra", c.c_size_t)]


class Payload(c.Union):
    _fields_ = [("keyboard", Keyboard), ("padding", c.c_byte * 32)]


class Input(c.Structure):
    _fields_ = [("kind", w.DWORD), ("payload", Payload)]


_send = bind("SendInput", w.UINT, w.UINT, c.POINTER(Input), c.c_int)
_register = bind("RegisterHotKey", w.BOOL, w.HWND, c.c_int, w.UINT, w.UINT)
_unregister = bind("UnregisterHotKey", w.BOOL, w.HWND, c.c_int)
_pid = bind("GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
_foreground = bind("GetForegroundWindow", w.HWND)
_visible = bind("IsWindowVisible", w.BOOL, w.HWND)
_title = bind("GetWindowTextW", c.c_int, w.HWND, w.LPWSTR, c.c_int)
_callback = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
_enum = bind("EnumWindows", w.BOOL, _callback, w.LPARAM)
_open = bind("OpenInputDesktop", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
_info = bind("GetUserObjectInformationW", w.BOOL, w.HANDLE, c.c_int,
             c.c_void_p, w.DWORD, c.POINTER(w.DWORD))
_close = bind("CloseDesktop", w.BOOL, w.HANDLE)


_map_key = bind("MapVirtualKeyW", w.UINT, w.UINT, w.UINT)
MAPVK_VK_TO_VSC_EX = 4
EXTENDED, KEYUP, SCANCODE = 1, 2, 8
# Navigation keys can share the base scan code of a non-extended numpad key.
EXTENDED_KEYS = {*range(33, 41), 45, 46, 111, 163, 165, 144}


@dataclass(frozen=True)
class ScanCode:
    code: int
    extended: bool


def resolve_scan(key):
    mapped = _map_key(key, MAPVK_VK_TO_VSC_EX)
    prefix, code = divmod(mapped, 256)
    if not code or prefix not in (0, 0xE0):
        raise ValueError("unsupported")
    return ScanCode(code, prefix == 0xE0 or key in EXTENDED_KEYS)


def send(key, up):
    flags = KEYUP if up else 0
    if isinstance(key, ScanCode):
        flags |= SCANCODE | (EXTENDED if key.extended else 0)
        event = Keyboard(0, key.code, flags)
    else:
        if key in EXTENDED_KEYS:
            flags |= EXTENDED
        event = Keyboard(key, 0, flags)
    packet = Input(1, Payload(keyboard=event))
    if _send(1, c.byref(packet), c.sizeof(packet)) != 1:
        raise OSError("input rejected")


class KeyboardInput:
    def __init__(self, emit=send):
        self.emit = emit
        self.held = None

    def down(self, key, *, scan_code=False):
        if self.held is not None:
            raise RuntimeError("already pressed")
        # Keep the original mapping for release even if the layout changes.
        stroke = resolve_scan(key) if scan_code else key
        self.emit(stroke, False)
        self.held = stroke

    def release(self):
        if self.held is not None:
            self.emit(self.held, True)
            self.held = None


_state = bind("GetAsyncKeyState", c.c_short, c.c_int)


def emergency_down(read=_state):
    # Only F12, only while a session is active. Ignore the unreliable history bit.
    return bool(read(EMERGENCY) & 0x8000)


class ShortcutError(OSError):
    def __init__(self, key, code):
        super().__init__(code, "hotkey unavailable")
        self.key = key


class Shortcuts:
    def __init__(self, hwnd, register=_register, unregister=_unregister):
        self.hwnd = hwnd
        self.add = register
        self.remove = unregister
        self.ids = set()

    def register(self, bindings):
        self.clear()
        for slot, key in bindings.items():
            # F12 is reserved by Windows. The worker checks it independently.
            if slot == 3 and key == EMERGENCY:
                continue
            if not self.add(self.hwnd, slot, 0x4000, key):  # MOD_NOREPEAT
                code = c.get_last_error()
                self.clear()
                raise ShortcutError(key, code)
            self.ids.add(slot)

    def clear(self):
        for slot in self.ids.copy():
            if not self.remove(self.hwnd, slot):
                raise OSError("cannot unregister")
            self.ids.remove(slot)


def pid(hwnd):
    value = w.DWORD()
    _pid(hwnd, c.byref(value))
    return value.value


class Windows:
    suspended = False

    def awake(self):
        if self.suspended:
            return False
        desktop = _open(0, False, 1)  # DESKTOP_READOBJECTS
        if not desktop:
            return False
        try:
            name = c.create_unicode_buffer(256)
            size = w.DWORD()
            return bool(_info(desktop, 2, name, c.sizeof(name), c.byref(size))
                        and name.value.lower() == "default")
        finally:
            _close(desktop)

    def exists(self, target):
        return pid(target.hwnd) == target.pid and target.pid > 0

    def focused(self, target):
        return _foreground() == target.hwnd and self.exists(target)

    def choices(self):
        from autokeyboard.core.ports import Target
        result = []

        @_callback
        def visit(hwnd, _):
            owner = pid(hwnd)
            if owner and owner != os.getpid() and _visible(hwnd):
                title = c.create_unicode_buffer(512)
                if _title(hwnd, title, len(title)):
                    result.append((title.value, Target(hwnd, owner)))
            return True

        if not _enum(visit, 0):
            raise OSError("enumeration failed")
        return result
