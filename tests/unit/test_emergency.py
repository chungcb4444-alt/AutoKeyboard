import sys
import pytest

if sys.platform != "win32":
    pytest.skip("Windows only", allow_module_level=True)

from autokeyboard.services.windows import Shortcuts, ShortcutError, emergency_down
from autokeyboard.models.config import Controls


@pytest.mark.parametrize("separate,expected", [(False, [117]), (True, [117, 118])])
def test_windows_reserved_key(separate, expected):
    calls = []
    def add(hwnd, slot, flags, key):
        calls.append(key)
        return key != 123
    keys = Shortcuts(1, add, lambda *args: True)
    keys.register(Controls(separate=separate).bindings())
    assert calls == expected
    keys.clear()
    assert not keys.ids


def test_conflict_preserves_error():
    import ctypes
    def fail(*args):
        ctypes.set_last_error(1409)
        return False
    with pytest.raises(ShortcutError) as exc:
        Shortcuts(1, fail).register(Controls().bindings())
    assert exc.value.key == 117 and exc.value.errno == 1409


def test_only_current_f12():
    calls = []
    assert emergency_down(lambda key: calls.append(key) or -32768)
    assert not emergency_down(lambda key: calls.append(key) or 1)
    assert calls == [123, 123]
