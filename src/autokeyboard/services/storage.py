import json
import os
import sys
from dataclasses import asdict, fields
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryFile

from autokeyboard.models.config import Controls, Task, check
from autokeyboard.models.library import Library, Settings


def data_folder(base=None, fallback=None):
    if base is None:
        base = (Path(sys.executable).parent if getattr(sys, "frozen", False)
                else Path(__file__).resolve().parents[3])
    folder = base / "data"
    try:
        folder.mkdir(exist_ok=True)
        with TemporaryFile(dir=folder):
            pass
        return folder, False
    except OSError:
        root = fallback or Path(os.environ["LOCALAPPDATA"])
        folder = root / "AutoKeyboard" / "data"
        folder.mkdir(parents=True, exist_ok=True)
        return folder, True


def unique(items):
    result = dict(items)
    check(len(result) == len(items), "bad")
    return result


def read(path):
    with path.open("rb") as file:
        data = file.read(1048577)
    check(len(data) <= 1048576, "bad")
    try:
        obj = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)
    except (RecursionError, ValueError) as exc:
        raise ValueError("bad") from exc
    check(type(obj) is dict and type(obj.get("schema_version")) is int, "bad")
    return obj


def write(path, data):
    encoded = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    check(len(encoded) <= 1048576, "bad")
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as f:
        f.write(encoded)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def valid_name(name):
    check(type(name) is str and 1 <= len(name) <= 64 and name.strip() == name
          and name.isprintable(), "bad")


def exact(cls, obj):
    check(type(obj) is dict and set(obj) == {f.name for f in fields(cls)}, "bad")


def parse_task(item, controls):
    check(type(item) is dict, "bad")
    item = {"override": None, "scan_code": False, **item}
    exact(Task, item)
    if item["override"] is not None:
        exact(Controls, item["override"])
        item["override"] = Controls(**item["override"])
    task = Task(**item)
    task.validate(controls)
    return task


def decode(data):
    version = data.pop("schema_version")
    if version == 0:  # early format without preferences
        check(set(data) == {"profiles", "last"}, "bad")
        data["settings"] = asdict(Settings())
    else:
        check(version == 1, "bad")
    exact(Library, data)
    prefs = data["settings"]
    exact(Settings, prefs)
    exact(Controls, prefs["controls"])
    prefs["controls"] = Controls(**prefs["controls"])
    settings = Settings(**prefs)
    settings.controls.bindings()
    check(settings.lang in ("vi", "en") and all(type(v) is bool for v in
          (settings.dark, settings.tray, settings.top)), "bad")
    profiles = data["profiles"]
    last = data["last"]
    check(type(profiles) is dict and type(last) is str and last in profiles, "bad")
    check(len({name.casefold() for name in profiles}) == len(profiles), "bad")
    tasks = {}
    for name, item in profiles.items():
        valid_name(name)
        tasks[name] = parse_task(item, settings.controls)
    return Library(tasks, last, settings)


class Store:
    def __init__(self, folder):
        self.path = folder / "library.json"

    def load(self):
        try:
            return decode(read(self.path))
        except FileNotFoundError:
            return Library()

    def save(self, library):
        payload = {"schema_version": 1, **asdict(library)}
        decode({"schema_version": 1, **asdict(library)})
        write(self.path, payload)

    def export(self, path, name, task):
        check(path.resolve() != self.path.resolve(), "bad")
        write(path, dict(schema_version=1, name=name, task=asdict(task)))

    def import_task(self, path, controls):
        data = read(path)
        check(set(data) == {"schema_version", "name", "task"} and data["schema_version"] == 1, "bad")
        valid_name(data["name"])
        task = parse_task(data["task"], controls)
        return data["name"], task
