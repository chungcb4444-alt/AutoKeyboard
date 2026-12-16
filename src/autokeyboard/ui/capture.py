from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout
from autokeyboard.models.config import KEYS


def virtual_key(event):
    vk = event.nativeVirtualKey()
    if vk in (16, 17, 18):
        scan = event.nativeScanCode()
        right = (scan & 255) == 54 if vk == 16 else bool(scan & 256)
        return 160 + (vk - 16) * 2 + int(right)
    if vk == 13 and event.nativeScanCode() & 256:
        return 0  # Numpad Enter cannot be uniquely registered by virtual key
    if vk:
        return vk
    key = event.key()
    if Qt.Key_F1 <= key <= Qt.Key_F24:
        return key - Qt.Key_F1 + 112
    if event.modifiers() & Qt.KeypadModifier and 48 <= key <= 57:
        return key + 48
    return {Qt.Key_Escape: 27, Qt.Key_Return: 13, Qt.Key_Tab: 9,
            Qt.Key_Backspace: 8}.get(key, key if 32 <= key <= 90 else 0)


class Capture(QDialog):
    def __init__(self, parent, validate):
        super().__init__(parent)
        self.msg = parent.msg
        self.validate = validate
        self.value = None
        self.setWindowTitle(self.msg("choose"))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(self.msg("prompt"), objectName="brand"))
        self.notice = QLabel()
        layout.addWidget(self.notice)
        self.cancel = QPushButton(self.msg("cancel"))
        self.cancel.clicked.connect(self.reject)
        self.cancel.installEventFilter(self)
        layout.addWidget(self.cancel)
        self.setMinimumWidth(340)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress:
            return self.event(event)
        return super().eventFilter(obj, event)

    def event(self, event):
        if event.type() == QEvent.KeyPress:
            if not event.isAutoRepeat():
                key = virtual_key(event)
                try:
                    if key not in KEYS:
                        raise ValueError("unsupported")
                    self.validate(key)
                except ValueError as exc:
                    self.notice.setText(self.msg(str(exc)))
                else:
                    self.value = key
                    self.accept()
            return True
        return super().event(event)
