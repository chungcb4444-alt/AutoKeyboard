import sys
import ctypes
import pytest

if sys.platform != "win32":
    pytest.skip("Windows ABI", allow_module_level=True)

from autokeyboard.services.windows import KeyboardInput, Shortcuts, Input


def test_abi_and_ownership():
    assert ctypes.sizeof(Input) == 40
    events = []
    keyboard = KeyboardInput(lambda *args: events.append(args))
    keyboard.release()
    keyboard.down(69)
    keyboard.release()
    keyboard.release()
    assert events == [(69, False), (69, True)]


def test_failed_down():
    def fail(key, up):
        assert not up
        raise OSError
    keyboard = KeyboardInput(fail)
    with pytest.raises(OSError):
        keyboard.down(69)
    keyboard.release()


def test_rollback():
    removed = []
    def add(hwnd, slot, flags, key):
        assert flags == 0x4000
        return slot != 2
    keys = Shortcuts(10, add, lambda h, i: removed.append(i) or True)
    with pytest.raises(OSError):
        keys.register({1: 117, 2: 118})
    assert removed == [1] and not keys.ids
