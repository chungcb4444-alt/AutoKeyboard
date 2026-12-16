from dataclasses import dataclass
from autokeyboard.core.ports import Target

KEYS = {i: chr(i) for i in (*range(48, 58), *range(65, 91))}
KEYS.update({112+i: f"F{i+1}" for i in range(24)})
KEYS.update({96+i: f"Num {i}" for i in range(10)})
KEYS.update({8: "Backspace", 9: "Tab", 13: "Enter", 27: "Esc", 32: "Space",
             33: "Page Up", 34: "Page Down", 35: "End", 36: "Home",
             37: "←", 38: "↑", 39: "→", 40: "↓", 45: "Insert", 46: "Delete",
             106: "Num *", 107: "Num +", 109: "Num -", 110: "Num .", 111: "Num /",
             160: "L Shift", 161: "R Shift", 162: "L Ctrl", 163: "R Ctrl",
             164: "L Alt", 165: "R Alt"})
EMERGENCY = 123


def check(ok, code="invalid"):
    if not ok:
        raise ValueError(code)


def integer(value, low, high):
    check(type(value) is int and low <= value <= high)
    return value


def period(h, m, s, ms):
    return (((integer(h, 0, 23)*60 + integer(m, 0, 59))*60
             + integer(s, 0, 59))*1000 + integer(ms, 0, 999))


@dataclass(frozen=True)
class Controls:
    start: int = 117
    stop: int = 118
    separate: bool = False

    def bindings(self):
        check(type(self.separate) is bool)
        for key in (self.start, self.stop):
            check(type(key) is int and key in KEYS and key < 160, "unsupported")
        result = {1: self.start, 3: EMERGENCY}
        if self.separate:
            result[2] = self.stop
        check(len(set(result.values())) == len(result), "conflict")
        return result


@dataclass(frozen=True)
class Task:
    key: int = 69
    interval: int = 1000
    hold: int = 50
    count: int = 100  # zero means unlimited
    delay: int = 3
    mode: str = "active"

    override: Controls | None = None
    scan_code: bool = False

    def validate(self, controls=None):
        controls = self.override or controls
        check(type(self.scan_code) is bool)
        check(type(self.key) is int and self.key in KEYS, "unsupported")
        integer(self.interval, 10, 86399999)
        integer(self.hold, 1, self.interval - 1)
        integer(self.count, 0, 2147483647)
        integer(self.delay, 0, 86399)
        check(self.mode in ("active", "target"))
        if controls:
            check(self.key not in controls.bindings().values(), "conflict")

    def ready(self, controls, target):
        self.validate(controls)
        if self.mode == "target":
            check(isinstance(target, Target) and target.pid > 0 and target.hwnd > 0, "missing")
        else:
            check(target is None, "missing")
