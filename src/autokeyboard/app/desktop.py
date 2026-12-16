"""Session resources owned by the UI thread."""
import ctypes as c
import logging
from ctypes import wintypes as w

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon

from autokeyboard.services.windows import Shortcuts, bind, emergency_down
from autokeyboard.ui.window import MainWindow

kernel = c.WinDLL("kernel32", use_last_error=True)
wts = c.WinDLL("wtsapi32", use_last_error=True)
_mutex = bind("CreateMutexW", w.HANDLE, c.c_void_p, w.BOOL, w.LPCWSTR, lib=kernel)
_close = bind("CloseHandle", w.BOOL, w.HANDLE, lib=kernel)
_watch = bind("WTSRegisterSessionNotification", w.BOOL, w.HWND, w.DWORD, lib=wts)
_unwatch = bind("WTSUnRegisterSessionNotification", w.BOOL, w.HWND, lib=wts)
_position = bind("SetWindowPos", w.BOOL, w.HWND, w.HWND, c.c_int, c.c_int,
                 c.c_int, c.c_int, w.UINT)


class Instance:
    def __init__(self, name=r"Local\AutoKeyboard.v1"):
        c.set_last_error(0)
        self.handle = _mutex(None, False, name)
        if not self.handle:
            raise c.WinError(c.get_last_error())
        self.first = c.get_last_error() != 183

    def close(self):
        if self.handle:
            _close(self.handle)
            self.handle = None


def icon():
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#215fcc"))
    p.drawRoundedRect(0, 0, 64, 64, 14, 14)
    p.setBrush(Qt.white)
    for y in (16, 28):
        for x in (10, 22, 34, 46):
            p.drawRoundedRect(x, y, 8, 8, 2, 2)
    p.drawRoundedRect(16, 41, 32, 7, 2, 2)
    p.end()
    return QIcon(pix)


class Desktop(MainWindow):
    def __init__(self, keyboard, windows, library, store, native=True):
        self.hwnd = None
        self.tray = None
        self.watching = False
        super().__init__(keyboard, windows, library, store)
        self.setWindowIcon(icon())
        if native:
            self.hwnd = int(self.winId())
            self.watching = bool(_watch(self.hwnd, 0))
            self.shortcuts = Shortcuts(self.hwnd)
            self.engine.emergency = emergency_down
        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        self.tray.setToolTip("Auto Keyboard")
        self.tray.activated.connect(self.activated)
        self.menu = QMenu(self)
        self.tray.setContextMenu(self.menu)
        self.update_platform()
        if native and QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()
        self.register()

    def register(self):
        if self.closing:
            return
        if self.hwnd and not self.watching:
            self.available = False
            QMessageBox.warning(self, "Auto Keyboard", self.tr2(
                "Không theo dõi được khóa máy. Đã vô hiệu hóa tác vụ.",
                "Cannot monitor session locks. Start disabled."))
            return
        super().register()

    def update_platform(self):
        self.menu.clear()
        self.menu.addAction(self.tr2("Hiện", "Show"), self.restore)
        self.menu.addAction(self.msg("stop"), self.engine.stop)
        self.menu.addAction(self.tr2("Thoát", "Exit"), self.close)
        if self.hwnd:
            top = self.library.settings.top
            _position(self.hwnd, -1 if top else -2, 0, 0, 0, 0, 0x13)

    def apply_settings(self):
        super().apply_settings()
        self.update_platform()

    def activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.restore()

    def restore(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def changeEvent(self, event):
        super().changeEvent(event)
        if (event.type() == QEvent.WindowStateChange and self.isMinimized()
                and self.tray and self.tray.isVisible() and self.library.settings.tray
                and QSystemTrayIcon.isSystemTrayAvailable()):
            QTimer.singleShot(0, self.hide_if_minimized)

    def hide_if_minimized(self):
        if self.isMinimized() and not self.closing:
            self.hide()

    def hotkey(self, slot):
        if self.closing:
            return
        controls = self.library.controls
        if slot in (2, 3) or (slot == 1 and self.engine.busy and not controls.separate):
            self.engine.stop()
            if slot == 3 and isinstance(QApplication.activeModalWidget(), QMessageBox):
                QApplication.activeModalWidget().reject()
        elif slot == 1 and not self.engine.busy and not QApplication.activeModalWidget():
            if self.windows.awake():
                self.group.button(0).click()
                if self.mode.currentIndex() == 0:
                    self.restore()
                self.begin()

    def nativeEvent(self, kind, message):
        msg = w.MSG.from_address(int(message))
        if msg.message == 0x0312:  # WM_HOTKEY
            self.hotkey(msg.wParam)
            return True, 0
        if msg.message == 0x02B1:  # WM_WTSSESSION_CHANGE
            if msg.wParam in (2, 4, 6, 7):
                self.windows.suspended = True
                self.hotkey(3)
            elif msg.wParam in (1, 3, 8):
                self.windows.suspended = False
        elif msg.message == 0x0218:  # WM_POWERBROADCAST
            if msg.wParam == 4:
                self.hotkey(3)
            elif msg.wParam in (7, 18):
                self.engine.stop()
        return super().nativeEvent(kind, message)

    def cleanup(self):
        if self.closing:
            return
        self.closing = True
        self.timer.stop()
        try:
            self.engine.shutdown()
        except Exception:
            logging.error("release failed during shutdown")
            self.alert("release_error")
        if self.shortcuts:
            try:
                self.shortcuts.clear()
            except OSError:
                logging.warning("shortcut cleanup failed")
        if self.watching:
            _unwatch(self.hwnd)
        self.tray.hide()

    def closeEvent(self, event):
        self.cleanup()
        event.accept()
        if self.hwnd:
            QApplication.quit()
