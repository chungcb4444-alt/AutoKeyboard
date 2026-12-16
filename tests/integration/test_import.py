def test_import():
    from PySide6 import QtWidgets
    from autokeyboard.app import main
    assert callable(main) and QtWidgets.QApplication
