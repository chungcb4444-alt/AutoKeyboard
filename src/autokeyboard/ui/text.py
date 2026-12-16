MESSAGES = {
    "ready": ("Sẵn sàng", "Ready"),
    "listening": ("Đang nhận phím", "Listening"),
    "countdown": ("Đếm ngược", "Countdown"),
    "running": ("Đang chạy", "Running"),
    "paused": ("Chờ cửa sổ đích", "Waiting for target"),
    "stopping": ("Đang dừng", "Stopping"),
    "stopped": ("Đã dừng", "Stopped"),
    "error": ("Lỗi", "Error"),
    "invalid": ("Kiểm tra cấu hình. Chu kỳ ≥ 10 ms, thời gian nhấn từ 1 ms và nhỏ hơn chu kỳ.",
                "Check settings. Interval ≥ 10 ms, press duration ≥ 1 ms and shorter than interval."),
    "conflict": ("Phím trùng với phím tắt.", "Shortcut conflict."),
    "unsupported": ("Không hỗ trợ phím này.", "Unsupported key."),
    "missing": ("Hãy chọn lại cửa sổ đích.", "Select the target window again."),
    "closed": ("Cửa sổ đích đã đóng.", "Target window closed."),
    "input_error": ("Không gửi được phím. Đã dừng.", "Input failed. Stopped."),
    "release_error": ("Không nhả được phím. Kiểm tra bàn phím và thoát ứng dụng.",
                      "Key release failed. Check your keyboard and exit."),
    "hotkey": ("Không đăng ký được phím tắt. Kiểm tra xung đột rồi áp dụng lại.",
               "Shortcut registration failed. Check conflicts and apply again."),
    "io": ("Không đọc hoặc ghi được dữ liệu.", "Cannot read or write data."),
    "bad": ("Dữ liệu không hợp lệ hoặc tên đã tồn tại.", "Invalid data or duplicate name."),
    "active": ("Cửa sổ hiện hành", "Active window"),
    "target": ("Cửa sổ đích có focus", "Target foreground"),
    "warning": ("Phím sẽ gửi vào mọi cửa sổ đang có focus, kể cả khi chuyển sang Word hoặc Chrome.",
                "Keys follow focus, including when switching to Word or Chrome."),
    "focus": ("Tạm dừng khi chuyển cửa sổ. Đóng đích sẽ dừng tác vụ.",
              "Pauses when focus changes. Closing the target stops the task."),
    "cancel": ("Hủy", "Cancel"),
    "stop": ("Dừng", "Stop"),
    "start": ("Bắt đầu", "Start"),
    "save": ("Lưu", "Save"),
    "profiles": ("Hồ sơ", "Profiles"),
    "settings": ("Cài đặt", "Settings"),
    "choose": ("Chọn phím", "Choose key"),
    "prompt": ("Nhấn một phím bất kỳ", "Press any key"),
}


def theme(dark):
    bg, panel, text, border, muted, blue = (
        ("#111722", "#1c2534", "#edf2fc", "#38465b", "#aabbd3", "#86bcff") if dark else
        ("#f1f5fb", "#ffffff", "#17253c", "#c6d3e6", "#4d617c", "#1857b8"))
    return f"""
    QWidget {{color:{text}; font:10pt "Segoe UI";}}
    QMainWindow,QDialog,QMenu,QWidget#page,QScrollArea {{background:{bg};}}
    QScrollArea {{border:0;}}
    QFrame#rail,QTableWidget,QAbstractItemView,QToolTip {{background:{panel}; color:{text};}}
    QLabel#brand {{font-size:16pt;font-weight:700;}}
    QLabel#hint {{color:{muted};}}
    QLabel#state {{color:{blue};font-weight:600;}}
    QGroupBox {{background:{panel};border:1px solid {border};border-radius:10px;
                margin-top:12px;padding:16px 10px 8px;}}
    QGroupBox::title {{subcontrol-origin:margin;left:14px;color:{blue};font-weight:600;}}
    QPushButton,QSpinBox,QComboBox,QLineEdit {{
        border:1px solid {border};border-radius:6px;background:{panel};padding:6px 10px;}}
    QSpinBox {{padding-right:10px;min-width:44px;}}
    QComboBox {{combobox-popup:0; padding-right:28px;min-width:44px;}}
    QComboBox::drop-down {{border:0;width:0px;}}
    QComboBox::down-arrow {{image:none;width:0px;height:0px;}}
    QFrame#comboPopup {{background:{panel};border:0;padding:0;}}
    QComboBox QListView {{border:1px solid {border};background:{panel};outline:0;
                          selection-background-color:#215fcc;selection-color:white;}}
    QComboBox QListView::item {{padding:6px 10px;}}
    QComboBox QListView::item:disabled {{color:{muted};}}
    QComboBox QListView::item:selected {{background:#215fcc;color:white;}}
    QPushButton:hover,QPushButton:focus,QSpinBox:focus,QComboBox:focus {{border-color:{blue};}}
    QPushButton:checked,QPushButton#start,QMenu::item:selected {{background:#215fcc;color:white;}}
    QPushButton#stop:enabled {{background:#bc3046;color:white;}}
    QPushButton#key {{font-size:15pt;font-weight:600;color:{blue};min-width:90px;}}
    QPushButton:disabled,QSpinBox:disabled,QComboBox:disabled {{color:{muted};background:{bg};}}
    QMenu::item {{padding:7px 20px;}}
    QTableWidget {{border:1px solid {border};border-radius:6px;
                   selection-background-color:#215fcc;selection-color:white;}}
    QHeaderView::section {{background:{panel};color:{muted};font-weight:600;
                          border:0;border-bottom:1px solid {border};padding:9px 12px;}}
    QTableWidget::item {{padding:0 9px;border:0;border-bottom:1px solid {border};}}
    QTableWidget::item:selected {{background:#215fcc;color:white;}}
    """
