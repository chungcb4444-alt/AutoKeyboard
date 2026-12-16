from dataclasses import asdict
import pytest
from autokeyboard.models.library import Library, Settings
from autokeyboard.models.config import Task
from autokeyboard.services.storage import Store, data_folder, write


def test_roundtrip(tmp_path):
    store = Store(tmp_path)
    lib = store.load()
    lib.profiles["Tiếng Việt"] = Task(mode="target")
    lib.last = "Tiếng Việt"
    lib.settings = Settings(lang="vi", dark=False)
    store.save(lib)
    assert store.load() == lib
    path = tmp_path / "profile.json"
    store.export(path, lib.last, lib.task)
    assert store.import_task(path, lib.settings.controls) == (lib.last, lib.task)


def test_atomic(tmp_path, monkeypatch):
    store = Store(tmp_path)
    store.save(Library())
    def fail(*args):
        raise OSError
    monkeypatch.setattr("os.replace", fail)
    with pytest.raises(OSError):
        store.save(Library(settings=Settings(lang="vi")))
    assert store.load() == Library()


@pytest.mark.parametrize("raw", [b"{", b"[]", b"null", b'{"schema_version":2}',
    b'{"schema_version":1,"name":"a","task":{}}', b'{"x":1,"x":2}', b"\xff"])
def test_bad(tmp_path, raw):
    store = Store(tmp_path)
    store.save(Library())
    path = tmp_path / "bad.json"
    path.write_bytes(raw)
    with pytest.raises(ValueError):
        store.import_task(path, Settings().controls)
    assert store.load() == Library()


def test_migration(tmp_path):
    store = Store(tmp_path)
    write(store.path, dict(schema_version=0, last="A", profiles={"A": asdict(Task())}))
    assert store.load() == Library({"A": Task()}, "A")
    with pytest.raises(ValueError):
        store.save(Library({"A": Task(count=False)}, "A"))
    assert store.load().last == "A"


def test_fallback(tmp_path):
    assert data_folder(tmp_path)[1] is False
    root = tmp_path / "readonly"
    root.write_text("file")
    path, fallback = data_folder(root, tmp_path)
    assert fallback and path.is_dir() and "AutoKeyboard" in path.parts


def test_previous_profile_and_mode_type(tmp_path):
    store = Store(tmp_path)
    data = asdict(Library())
    del data["profiles"]["Default"]["scan_code"]
    write(store.path, dict(schema_version=1, **data))
    assert not store.load().task.scan_code
    with pytest.raises(ValueError):
        store.save(Library({"Default": Task(scan_code=1)}))


def test_new_library_defaults_to_english_and_respects_saved_choice(tmp_path):
    store = Store(tmp_path)
    assert store.load().settings.lang == "en"
    store.save(Library(settings=Settings(lang="vi")))
    assert Store(tmp_path).load().settings.lang == "vi"
