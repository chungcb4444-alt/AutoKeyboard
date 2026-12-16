from dataclasses import replace
from math import ceil
from pathlib import Path
from PySide6.QtWidgets import QFileDialog, QInputDialog
from PySide6.QtCore import QPointF, Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QHeaderView, QListView
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QComboBox, QFormLayout, QFrame,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPushButton, QRadioButton, QScrollArea, QSpinBox, QStackedWidget,
    QTableWidget, QVBoxLayout, QWidget,
)
from autokeyboard import __version__
from autokeyboard.core.engine import Engine, State
from autokeyboard.models.config import KEYS, Controls, Task, period, check
from autokeyboard.models.library import Library, Settings
from .capture import Capture
from .text import MESSAGES, theme


def button(title, slot, style=""):
    widget = QPushButton(title, objectName=style)
    widget.clicked.connect(lambda: slot())
    return widget


def spin(low, high, value=0):
    box = QSpinBox()
    box.setRange(low, high)
    box.setValue(value)
    box.setKeyboardTracking(False)
    box.setButtonSymbols(QSpinBox.NoButtons)
    return box


def row(*widgets):
    layout = QHBoxLayout()
    for widget in widgets:
        layout.addWidget(QLabel(widget) if isinstance(widget, str) else widget)
    return layout


def duration(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes//60:02}:{minutes%60:02}:{seconds:02}"


class CompactCombo(QComboBox):
    """A theme-aware list and a single, DPI-independent chevron."""

    def __init__(self):
        super().__init__()
        self.setView(QListView())
        self.view().window().setObjectName("comboPopup")

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setOpacity(.72)
        painter.setPen(QPen(self.palette().text().color(), 1.5, Qt.SolidLine,
                            Qt.RoundCap, Qt.RoundJoin))
        x, y = self.width() - 15, self.height() / 2
        painter.drawPolyline([QPointF(x - 4, y - 2), QPointF(x, y + 2), QPointF(x + 4, y - 2)])
        painter.end()


class MainWindow(QMainWindow):
    changed = Signal()

    def __init__(self, keyboard, windows, library=None, store=None):
        self.store = store
        super().__init__()
        self.library = library or Library()
        self.windows = windows
        self.engine = Engine(keyboard, windows, self.changed.emit)
        self.changed.connect(self.sync, Qt.QueuedConnection)
        self.shortcuts = None
        self.available = True
        self.closing = False
        self.setWindowTitle("Auto Keyboard")
        self.resize(930, 530)
        self.build()
        self.timer = QTimer(self, interval=75)
        self.timer.timeout.connect(self.sync)
        self.timer.start()

    def tr2(self, vi, en):
        return en if self.library.settings.lang == "en" else vi

    def msg(self, code):
        return self.tr2(*MESSAGES[code])

    def build(self, page=0):
        t = self.tr2
        root = QWidget(objectName="page")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 14, 0)
        rail = QFrame(objectName="rail")
        nav = QVBoxLayout(rail)
        nav.setContentsMargins(14, 24, 14, 18)
        nav.addWidget(QLabel("Auto Keyboard", objectName="brand"))
        nav.addWidget(QLabel("v" + __version__, objectName="hint"))
        nav.addSpacing(24)
        self.stack = QStackedWidget()
        self.group = QButtonGroup(root)
        for i, (title, make) in enumerate(zip(
            ("Auto Keyboard", self.msg("profiles"), self.msg("settings")),
            (self.editor, self.profiles, self.settings_page)
        )):
            item = QPushButton(title, checkable=True)
            self.group.addButton(item, i)
            nav.addWidget(item)
            content = QWidget(objectName="page")
            box = QVBoxLayout(content)
            box.setSpacing(12)
            make(box)
            scroll = QScrollArea(widgetResizable=True)
            scroll.setWidget(content)
            self.stack.addWidget(scroll)
        self.group.idClicked.connect(self.stack.setCurrentIndex)
        self.group.button(page).click()
        nav.addStretch()
        nav.addWidget(QLabel(t("Dừng khẩn cấp","Emergency stop"), objectName="hint"))
        nav.addWidget(QLabel(t("Giữ F12", "Hold F12"), objectName="brand"))
        self.theme_button = button("", self.flip)
        nav.addWidget(self.theme_button)
        layout.addWidget(rail)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.render_theme()
        self.load_task()
        self.sync()

    def render_theme(self):
        dark = self.library.settings.dark
        self.setStyleSheet(theme(dark))
        self.theme_button.setText(self.tr2("Giao diện sáng", "Light mode") if dark
                                  else self.tr2("Giao diện tối", "Dark mode"))

    def flip(self):
        prefs = replace(self.library.settings, dark=not self.library.settings.dark)
        self.commit(replace(self.library, settings=prefs))
        self.render_theme()

    def editor(self, box):
        t = self.tr2
        self.config = QWidget()
        form = QVBoxLayout(self.config)
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(10)
        self.names = CompactCombo()
        self.names.addItems(self.library.profiles)
        self.names.setCurrentText(self.library.last)
        self.names.currentTextChanged.connect(self.select)
        self.save = button(self.msg("save"), self.save_task)
        form.addLayout(row(t("Hồ sơ", "Profile"), self.names, self.save))
        group = QGroupBox(t("Phím và thời gian", "Key and timing"))
        grid = QGridLayout(group)
        self.key = button("", lambda: self.capture("key"), "key")
        self.hold = spin(1, 86399998)
        grid.addLayout(row(self.key, button(self.msg("choose"), lambda: self.capture("key")),
                           t("Nhấn (ms)", "Press (ms)"), self.hold), 0, 0)
        self.units = [spin(0, n) for n in (23, 59, 59, 999)]
        h, m, s, ms = self.units
        grid.addLayout(row(t("Chu kỳ", "Interval"), h, t("giờ","h"), m, t("phút","min"),
                           s, t("giây","s"), ms, "ms"), 1, 0)
        self.forever = QRadioButton(t("Vô hạn", "Unlimited"))
        self.finite = QRadioButton(t("Số lần", "Count"))
        self.count = spin(1, 2147483647, 100)
        self.finite.toggled.connect(self.count.setEnabled)
        self.delay = spin(0, 86399)
        grid.addLayout(row(self.forever, self.finite, self.count,
                           t("Đếm ngược (s)", "Countdown (s)"), self.delay), 2, 0)
        self.scan_code = QCheckBox(t("Gửi theo vị trí phím (Scan code)", "Send by key position (Scan code)"))
        self.scan_code.setToolTip(t("Dùng mã quét của Windows. Ký tự có thể thay đổi theo bố cục bàn phím.",
                                    "Use Windows scan codes. Characters can vary by keyboard layout."))
        grid.addWidget(self.scan_code, 3, 0)
        form.addWidget(group)
        group = QGroupBox(t("Nơi nhận phím", "Destination"))
        dest = QVBoxLayout(group)
        self.mode = CompactCombo()
        self.mode.addItems([self.msg("active"), self.msg("target"),
                            t("Chạy nền • Không hỗ trợ", "Background • Unavailable")])
        self.mode.model().item(2).setEnabled(False)
        self.targets = CompactCombo()
        self.targets.setMinimumContentsLength(14)
        self.targets.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.refresh = button(t("Làm mới", "Refresh"), self.refresh_targets)
        dest.addLayout(row(self.mode, self.targets, self.refresh))
        self.hint = QLabel(objectName="hint", wordWrap=True)
        dest.addWidget(self.hint)
        self.mode.currentIndexChanged.connect(self.mode_changed)
        form.addWidget(group)
        box.addWidget(self.config)
        box.addStretch()
        self.status = QLabel(objectName="state", wordWrap=True)
        self.stats = QLabel(objectName="hint")
        self.stats.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        box.addLayout(row(self.status, self.stats))
        self.start = button("", self.begin, "start")
        self.stop = button(self.msg("stop"), self.engine.stop, "stop")
        for btn in (self.start, self.stop):
            btn.setMinimumHeight(44)
        box.addLayout(row(self.start, self.stop))

    def profiles(self, box):
        t = self.tr2
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([t("Tên","Name"), t("Phím","Key"),
                                               t("Chu kỳ (ms)", "Interval (ms)"), t("Chế độ","Mode")])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(36)
        header = self.table.horizontalHeader()
        header.setHighlightSections(False)
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setSectionResizeMode(QHeaderView.Stretch)
        for column in (1, 2):
            header.setSectionResizeMode(column, QHeaderView.ResizeToContents)
        self.table.doubleClicked.connect(self.edit)
        box.addWidget(self.table)
        box.addLayout(row(button(t("Tạo mới","New"), lambda: self.modify("new")),
                          button(t("Chỉnh sửa","Edit"), self.edit),
                          button(t("Sao chép","Duplicate"), lambda: self.modify("copy")),
                          button(t("Đổi tên","Rename"), lambda: self.modify("rename")),
                          button(t("Xóa","Delete"), lambda: self.modify("delete"))))
        box.addLayout(row(button(t("Nhập JSON","Import JSON"), lambda: self.modify("import")),
                          button(t("Xuất JSON","Export JSON"), lambda: self.modify("export"))))

    def selected(self):
        index = self.table.currentRow()
        return list(self.library.profiles)[index] if index >= 0 else self.library.last

    def edit(self):
        self.names.setCurrentText(self.selected())
        self.group.button(0).click()

    def ask_name(self, initial):
        dialog = QInputDialog(self)
        dialog.setWindowTitle(self.msg("profiles"))
        dialog.setLabelText(self.tr2("Tên hồ sơ", "Profile name"))
        dialog.setTextValue(initial)
        dialog.setOkButtonText(self.msg("save"))
        dialog.setCancelButtonText(self.msg("cancel"))
        return dialog.textValue().strip() if dialog.exec() else None

    def modify(self, action):
        if self.engine.busy:
            return
        profiles = self.library.profiles.copy()
        old = self.selected()
        task = profiles[old]
        name = old
        try:
            if action == "delete":
                if len(profiles) == 1:
                    QMessageBox.information(self, "Auto Keyboard", self.tr2("Cần giữ ít nhất một hồ sơ.", "Keep at least one profile."))
                    return
                if not self.confirm(self.tr2("Xóa hồ sơ ", "Delete profile ") + old + "?"):
                    return
                del profiles[old]
                name = self.library.last if self.library.last in profiles else next(iter(profiles))
            elif action == "export":
                path = QFileDialog.getSaveFileName(self, self.msg("profiles"), "profile.json", "JSON (*.json)")[0]
                if path:
                    self.store.export(Path(path), old, task)
                return
            else:
                if action == "import":
                    path = QFileDialog.getOpenFileName(self, self.msg("profiles"), "", "JSON (*.json)")[0]
                    if not path:
                        return
                    name, task = self.store.import_task(Path(path), self.library.settings.controls)
                else:
                    if action == "rename":
                        del profiles[old]
                    if action == "new":
                        task = Task()
                        reserved = self.library.settings.controls.bindings().values()
                        if task.key in reserved:
                            task = replace(task, key=next(k for k in range(65, 91) if k not in reserved))
                    name = self.ask_name(old if action == "rename" else "")
                    if name is None:
                        return
                check(name not in profiles, "bad")
                profiles[name] = task
            if self.commit(replace(self.library, profiles=profiles, last=name)):
                self.names.blockSignals(True)
                self.names.clear()
                self.names.addItems(profiles)
                self.names.setCurrentText(name)
                self.names.blockSignals(False)
                self.load_task()
                self.register()
        except ValueError:
            self.alert("bad")
        except OSError:
            self.alert("io")

    def commit(self, library):
        try:
            if self.store:
                self.store.save(library)
        except ValueError as exc:
            self.alert(str(exc) if str(exc) in MESSAGES else "bad")
            return False
        except OSError:
            self.alert("io")
            return False
        self.library = library
        return True

    def settings_page(self, box):
        t = self.tr2
        settings = self.library.settings
        controls = self.library.controls
        group = QGroupBox(self.msg("settings"))
        form = QFormLayout(group)
        self.language = CompactCombo()
        self.language.addItems(["Tiếng Việt", "English"])
        self.language.setCurrentIndex(int(settings.lang == "en"))
        form.addRow(t("Ngôn ngữ","Language"), self.language)
        self.separate = QCheckBox(t("Phím bắt đầu và dừng riêng", "Separate start and stop keys"))
        self.separate.setChecked(controls.separate)
        self.custom = QCheckBox(t("Phím tắt riêng cho hồ sơ này", "Override shortcuts for this profile"))
        self.custom.setChecked(self.library.task.override is not None)
        self.custom.toggled.connect(self.reset_controls)
        form.addRow(self.custom)
        form.addRow(self.separate)
        self.start_key = button(KEYS[controls.start], lambda: self.capture("start_key"))
        self.stop_key = button(KEYS[controls.stop], lambda: self.capture("stop_key"))
        self.stop_key.setEnabled(controls.separate)
        self.separate.toggled.connect(self.stop_key.setEnabled)
        form.addRow(t("Bắt đầu / Bật tắt", "Start / Toggle"), self.start_key)
        form.addRow(self.msg("stop"), self.stop_key)
        self.tray_setting = QCheckBox(t("Thu nhỏ vào khay hệ thống", "Minimize to system tray"))
        self.top = QCheckBox(t("Luôn trên cùng", "Always on top"))
        self.tray_setting.setChecked(settings.tray)
        self.top.setChecked(settings.top)
        form.addRow(self.tray_setting)
        form.addRow(self.top)
        self.apply = button(t("Áp dụng", "Apply"), self.apply_settings, "start")
        form.addRow(self.apply)
        box.addWidget(group)
        box.addStretch()

    def reset_controls(self):
        ctrl = self.library.controls if self.custom.isChecked() else self.library.settings.controls
        self.start_key.setText(KEYS[ctrl.start])
        self.stop_key.setText(KEYS[ctrl.stop])
        self.separate.setChecked(ctrl.separate)

    def controls(self):
        return Controls(self.code(self.start_key), self.code(self.stop_key), self.separate.isChecked())

    def code(self, btn):
        return next(k for k, name in KEYS.items() if name == btn.text())

    def alert(self, code):
        QMessageBox.warning(self, "Auto Keyboard", self.msg(code))

    def register(self):
        if self.shortcuts:
            try:
                self.shortcuts.register(self.library.controls.bindings())
            except OSError as exc:
                self.available = False
                key = KEYS.get(getattr(exc, "key", None))
                if key:
                    QMessageBox.warning(self, "Auto Keyboard",
                                        f"{key} · Windows {exc.errno}\n{self.msg('hotkey')}")
                else:
                    self.alert("hotkey")
                return
        self.available = True

    def capture(self, field):
        if not self.engine.listen(True):
            return

        def validate(key):
            if field == "key":
                check(key not in self.library.controls.bindings().values(), "conflict")
            else:
                ctrl = replace(self.controls(), **{field.split("_")[0]: key})
                check(self.code(self.key) not in ctrl.bindings().values(), "conflict")

        try:
            if self.shortcuts:
                self.shortcuts.clear()
            dlg = Capture(self, validate)
            if dlg.exec():
                getattr(self, field).setText(KEYS[dlg.value])
        except OSError:
            self.alert("hotkey")
        finally:
            self.register()
            self.engine.listen(False)

    def apply_settings(self):
        controls = self.controls()
        try:
            check(self.code(self.key) not in controls.bindings().values(), "conflict")
        except ValueError as exc:
            self.alert(str(exc))
            return
        prefs = Settings(("vi", "en")[self.language.currentIndex()],
                                         self.library.settings.dark, self.tray_setting.isChecked(),
                                         self.top.isChecked(),
                                         self.library.settings.controls if self.custom.isChecked() else controls)
        task = replace(self.library.task, override=controls if self.custom.isChecked() else None)
        profiles = {**self.library.profiles, self.library.last: task}
        if not self.commit(replace(self.library, profiles=profiles, settings=prefs)):
            return
        self.build(2)
        self.register()

    def refresh_targets(self):
        self.targets.clear()
        self.targets.addItem(self.tr2("Chọn cửa sổ", "Select window"), None)
        try:
            for title, target in self.windows.choices():
                self.targets.addItem(f"{title}  [{target.pid}]", target)
        except OSError:
            self.alert("missing")

    def mode_changed(self):
        specific = self.mode.currentIndex() == 1
        self.targets.setVisible(specific)
        self.refresh.setVisible(specific)
        self.hint.setText(self.msg("focus" if specific else "warning"))
        if specific and not self.targets.count():
            self.refresh_targets()

    def select(self, name):
        if self.commit(replace(self.library, last=name)):
            self.load_task()
            self.register()
        else:
            self.names.blockSignals(True)
            self.names.setCurrentText(self.library.last)
            self.names.blockSignals(False)

    def load_task(self):
        from PySide6.QtWidgets import QTableWidgetItem
        task = self.library.task
        self.key.setText(KEYS[task.key])
        self.hold.setValue(task.hold)
        for field, scale, limit in zip(self.units, (3600000, 60000, 1000, 1), (24, 60, 60, 1000)):
            field.setValue(task.interval // scale % limit)
        self.count.setValue(task.count or 100)
        (self.finite if task.count else self.forever).setChecked(True)
        self.count.setEnabled(bool(task.count))
        self.delay.setValue(task.delay)
        self.scan_code.setChecked(task.scan_code)
        self.targets.clear()
        self.mode.setCurrentIndex(int(task.mode == "target"))
        self.mode_changed()
        self.table.setRowCount(len(self.library.profiles))
        for i, (name, data) in enumerate(self.library.profiles.items()):
            for j, text in enumerate((name, KEYS[data.key], str(data.interval), self.msg(data.mode))):
                item = QTableWidgetItem(text)
                item.setToolTip(text)
                self.table.setItem(i, j, item)
        self.table.selectRow(self.names.currentIndex())
        self.custom.setChecked(task.override is not None)
        self.reset_controls()
        ctrl = self.library.controls
        self.start.setText(self.msg("start") + "   ·   " + KEYS[ctrl.start])
        self.stop.setText(self.msg("stop") + "   ·   " + KEYS[ctrl.stop if ctrl.separate else ctrl.start])

    def task(self):
        task = Task(self.code(self.key), period(*(u.value() for u in self.units)),
                    self.hold.value(), self.count.value() if self.finite.isChecked() else 0,
                    self.delay.value(), ("active", "target")[self.mode.currentIndex()],
                    self.library.task.override, scan_code=self.scan_code.isChecked())
        task.validate(self.library.controls)
        return task

    def save_task(self):
        try:
            profiles = {**self.library.profiles, self.library.last: self.task()}
            target = self.targets.currentData()
            if self.commit(replace(self.library, profiles=profiles)):
                self.load_task()
                for i in range(self.targets.count()):
                    if self.targets.itemData(i) == target:
                        self.targets.setCurrentIndex(i)
                        break
        except ValueError as exc:
            self.alert(str(exc))

    def confirm(self, text):
        box = QMessageBox(QMessageBox.Warning, "Auto Keyboard", text, parent=self)
        ok = box.addButton(self.tr2("Đồng ý", "Confirm"), QMessageBox.AcceptRole)
        cancel = box.addButton(self.msg("cancel"), QMessageBox.RejectRole)
        box.setTextFormat(Qt.PlainText)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() == ok

    def begin(self):
        if self.engine.busy or not self.available or QApplication.activeModalWidget():
            return
        try:
            task = self.task()
            target = self.targets.currentData() if task.mode == "target" else None
            if task.mode == "active" and not self.confirm(self.msg("warning")):
                return
            self.engine.start(task, self.library.controls, target)
            self.sync()
        except ValueError as exc:
            self.alert(str(exc))

    def sync(self):
        if self.closing:
            return
        e = self.engine
        busy = e.busy
        idle = not busy and e.state != State.LISTENING
        self.config.setEnabled(idle)
        self.theme_button.setEnabled(idle)
        for i in (1, 2):
            self.group.button(i).setEnabled(idle)
            self.stack.widget(i).setEnabled(idle)
        self.start.setEnabled(idle and self.available and not e.unsafe)
        self.stop.setEnabled(busy)
        elapsed = e.clock.now() - e.started if busy else e.elapsed
        status = self.msg(e.state)
        if e.state == State.COUNTDOWN:
            status += f"  {max(0, ceil(self.delay.value()-elapsed))} s"
        if e.error or not self.available:
            status = self.msg(e.error or "hotkey")
        self.status.setText(status)
        self.stats.setText(duration(elapsed))

    def closeEvent(self, event):
        self.closing = True
        self.timer.stop()
        self.engine.shutdown()
        event.accept()
