"""Hidden packaged smoke test. No global shortcuts or real input."""
from pathlib import Path
from tempfile import TemporaryDirectory

from autokeyboard.app.desktop import Desktop
from autokeyboard.services.storage import Store


class Inert:
    def release(self):
        pass

    def choices(self):
        return []


def smoke(app):
    with TemporaryDirectory() as folder:
        store = Store(Path(folder))
        for language in ("en", "vi"):
            window = Desktop(Inert(), Inert(), store.load(), store, native=False)
            try:
                app.processEvents()
                if (window.engine.thread is not None or window.engine.count
                        or window.library.settings.lang != language
                        or window.status.text() != ("Ready" if language == "en" else "Sẵn sàng")
                        or window.grab().isNull() or len(window.menu.actions()) != 3):
                    return 2
                if language == "en":
                    window.language.setCurrentIndex(0)
                    window.apply.click()
            finally:
                window.close()
    return 0
