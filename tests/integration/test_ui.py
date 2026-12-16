from PySide6.QtCore import QTimer, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
import pytest
from autokeyboard.ui.window import MainWindow
from autokeyboard.core.ports import Target


class Fake:
    def choices(self):
        return [("Example", Target(123, 123))]

    def awake(self):
        return True

    def exists(self, target):
        return True

    def focused(self, target):
        return False

    def release(self):
        pass

    def down(self, key, *, scan_code=False):
        raise AssertionError("unexpected")


@pytest.fixture
def window():
    app = QApplication.instance() or QApplication([])
    w = MainWindow(Fake(), Fake())
    w.show()
    app.processEvents()
    yield w
    w.close()
    app.processEvents()


def test_capture(window):
    def press():
        d = QApplication.activeModalWidget()
        QTest.keyClick(d, Qt.Key_F6)
        if d.isVisible() and d.notice.text():
            QTest.keyClick(d, Qt.Key_Escape)
        else:
            d.reject()
    QTimer.singleShot(0, press)
    window.key.click()
    assert window.key.text() == "Esc"
    QTimer.singleShot(0, lambda: QApplication.activeModalWidget().cancel.click())
    window.key.click()
    assert window.key.text() == "Esc"


def test_ui(window):
    w = window
    assert w.start.isEnabled() and not w.stop.isEnabled()
    w.theme_button.click()
    assert not w.library.settings.dark
    w.group.button(2).click()
    assert w.language.currentText() == "English"
    assert w.status.text() == "Ready"
    w.language.setCurrentIndex(0)
    w.apply.click()
    assert w.status.text() == "Sẵn sàng"
    w.language.setCurrentIndex(1)
    w.apply.click()
    assert w.stack.currentIndex() == 2 and "Start" in w.start.text()
    w.group.button(0).click()
    w.mode.setCurrentIndex(1)
    w.targets.setCurrentIndex(1)
    w.start.click()
    assert w.stop.isEnabled() and not w.config.isEnabled()
    assert not w.group.button(1).isEnabled()
    w.stop.click()
    w.engine.thread.join(1)
    w.sync()
    assert w.start.isEnabled() and not w.engine.count


def test_cancel_active(window):
    window.confirm = lambda text: False
    window.begin()
    assert window.engine.thread is None


def test_crud(window, tmp_path):
    from autokeyboard.services.storage import Store
    w = window
    w.store = Store(tmp_path)
    w.ask_name = lambda old: "A"
    w.modify("new")
    w.hold.setValue(99)
    w.save.click()
    w.ask_name = lambda old: "B"
    w.modify("copy")
    assert w.library.task.hold == 99
    w.ask_name = lambda old: "C"
    w.modify("rename")
    assert w.store.load().last == "C"
    w.confirm = lambda text: True
    w.modify("delete")
    assert list(w.library.profiles) == ["Default", "A"]
    w.names.setCurrentText("A")
    w.theme_button.click()
    restored = w.store.load()
    assert restored.last == "A" and not restored.settings.dark
    assert restored.task.hold == 99 and not w.engine.busy


def test_profile_shortcuts(window, tmp_path):
    from autokeyboard.services.storage import Store
    w = window
    w.store = Store(tmp_path)
    w.ask_name = lambda name: "Custom"
    w.modify("new")
    w.custom.setChecked(True)
    w.start_key.setText("F8")
    w.apply.click()
    assert w.store.load().controls.start == 119
    w.names.setCurrentText("Default")
    assert w.library.controls.start == 117
    w.names.setCurrentText("Custom")
    assert w.start_key.text() == "F8" and w.custom.isChecked()
    w.custom.setChecked(False)
    w.apply.click()
    assert w.store.load().controls.start == 117


def test_capture_space_on_focused_button(window):
    def press():
        dlg = QApplication.activeModalWidget()
        QTest.keyClick(dlg.cancel, Qt.Key_Space)
        if dlg.isVisible():
            dlg.reject()
    QTimer.singleShot(0, press)
    window.key.click()
    assert window.key.text() == "Space"


def test_scan_profile(window, tmp_path):
    from autokeyboard.services.storage import Store
    window.store = Store(tmp_path)
    assert not window.scan_code.isChecked()
    window.scan_code.click()
    window.save.click()
    assert window.store.load().task.scan_code is True
    window.scan_code.click()
    window.load_task()
    assert window.scan_code.isChecked()


@pytest.mark.parametrize("english", [False, True])
def test_compact_controls(window, english):
    from PySide6.QtCore import QPoint
    window.language.setCurrentIndex(int(english))
    window.apply.click()
    assert window.library.settings.lang == ("en" if english else "vi")
    if english:
        window.theme_button.click()
    window.group.button(0).click()
    assert window.stack.currentIndex() == 0
    QApplication.processEvents()
    assert window.table.verticalHeader().isHidden()
    assert window.table.columnCount() == 4
    assert window.stats.text() == "00:00:00"
    window.engine.count = 3
    window.engine.elapsed = 62
    window.sync()
    assert window.stats.text() == "00:01:02"
    assert window.engine.count == 3 and window.task().count == 100

    box = window.mode
    QTest.mouseClick(box, Qt.LeftButton, pos=QPoint(box.width()-15, box.height()//2))
    QApplication.processEvents()
    view = box.view()
    assert view.isVisible()
    assert not box.model().item(2).isEnabled()
    # Qt ignores a second release immediately after opening the popup.
    # Wait through its double-click interval, as with a standard QComboBox.
    QTest.qWait(QApplication.doubleClickInterval() + 100)
    item = box.model().index(1, 0)
    QTest.mouseClick(view.viewport(), Qt.LeftButton, pos=view.visualRect(item).center())
    QApplication.processEvents()
    assert not view.isVisible()
    assert window.task().mode == "target"
    assert window.targets.isVisible()
    window.targets.setCurrentIndex(1)
    assert window.targets.currentData() == Target(123, 123)
