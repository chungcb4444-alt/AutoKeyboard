import logging
import sys
from logging.handlers import RotatingFileHandler


def main():
    if sys.platform != "win32" or sys.maxsize < 2**32:
        raise SystemExit("Windows x64 required")
    from PySide6.QtWidgets import QApplication, QMessageBox
    from autokeyboard.app.desktop import Desktop, Instance
    from autokeyboard.services.storage import Store, data_folder
    from autokeyboard.services.windows import KeyboardInput, Windows

    app = QApplication(sys.argv)
    app.setApplicationName("Auto Keyboard")
    app.setStyle("Fusion")
    if sys.argv[1:] == ["--smoke-test"]:
        from autokeyboard.app.smoke import smoke
        return smoke(app)
    instance = Instance()
    try:
        if not instance.first:
            QMessageBox.information(None, "Auto Keyboard",
                                    "Ứng dụng đang mở. / Already running.")
            return 0
        try:
            folder, fallback = data_folder()
            store = Store(folder)
            library = store.load()
            handler = RotatingFileHandler(folder / "app.log", maxBytes=131072,
                                          backupCount=2, encoding="utf-8")
        except (OSError, ValueError):
            QMessageBox.critical(None, "Auto Keyboard",
                                 "Không thể mở dữ liệu. Kiểm tra library.json và quyền ghi.\n"
                                 "Cannot load data. Check library.json and write access.")
            return 1
        logging.basicConfig(level=logging.INFO, handlers=[handler],
                            format="%(asctime)s %(levelname)s %(message)s")
        logging.info("startup")
        window = Desktop(KeyboardInput(), Windows(), library, store)
        app.aboutToQuit.connect(window.cleanup)
        window.show()
        if fallback:
            QMessageBox.information(window, "Auto Keyboard", window.tr2(
                "Không ghi được cạnh EXE. Dữ liệu được lưu tại ",
                "Portable folder unavailable. Saving data in ") + str(folder))
        try:
            return app.exec()
        finally:
            window.cleanup()
            logging.info("shutdown")
            handler.close()
    finally:
        instance.close()
