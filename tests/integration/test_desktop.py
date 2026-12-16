import sys
from uuid import uuid4
import pytest
from PySide6.QtWidgets import QApplication

if sys.platform != "win32":
    pytest.skip("Windows only", allow_module_level=True)

from autokeyboard.app.desktop import Desktop, Instance
from autokeyboard.models.library import Library
from autokeyboard.services.storage import Store
from autokeyboard.services.windows import Windows
from autokeyboard.core.ports import Target


class Platform:
    def choices(self):
        return [("Test", Target(12, 34))]

    def awake(self):
        return True

    def exists(self, target):
        return True

    def focused(self, target):
        return False

    def release(self):
        pass

    def register(self, keys):
        self.keys = keys

    def clear(self):
        self.keys = {}


def test_platform():
    name = "Local\\Test-" + uuid4().hex
    a = Instance(name)
    b = Instance(name)
    try:
        assert a.first and not b.first
        assert isinstance(Windows().awake(), bool)
        assert not Windows().exists(Target(0, 1))
    finally:
        b.close()
        a.close()


@pytest.fixture
def desktop(tmp_path):
    app = QApplication.instance() or QApplication([])
    fake = Platform()
    w = Desktop(fake, fake, Library(), Store(tmp_path), native=False)
    w.shortcuts = fake
    w.register()
    w.show()
    app.processEvents()
    yield w
    w.close()
    app.processEvents()


def test_hotkey_tray_shutdown(desktop):
    w = desktop
    assert w.shortcuts.keys == {1: 117, 3: 123}
    w.mode.setCurrentIndex(1)
    w.targets.setCurrentIndex(1)
    w.hotkey(1)
    assert w.engine.busy
    w.hotkey(3)
    w.engine.thread.join(1)
    assert not w.engine.busy
    w.sync()
    w.hotkey(1)
    w.menu.actions()[1].trigger()
    w.engine.thread.join(1)
    assert not w.engine.busy
    w.menu.actions()[2].trigger()
    assert w.closing and not w.shortcuts.keys and not w.tray.isVisible()


def test_registration_failure(desktop):
    def fail(keys):
        raise OSError
    errors = []
    desktop.alert = errors.append
    desktop.shortcuts.register = fail
    desktop.register()
    desktop.sync()
    assert errors == ["hotkey"] and not desktop.start.isEnabled()
    desktop.hotkey(1)
    assert not desktop.engine.busy
