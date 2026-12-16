from dataclasses import dataclass, field
from .config import Controls, Task


@dataclass(frozen=True)
class Settings:
    lang: str = "en"
    dark: bool = True
    tray: bool = False
    top: bool = False
    controls: Controls = Controls()


@dataclass
class Library:
    profiles: dict[str, Task] = field(default_factory=lambda: {"Default": Task()})
    last: str = "Default"
    settings: Settings = Settings()

    @property
    def task(self):
        return self.profiles[self.last]

    @property
    def controls(self):
        return self.task.override or self.settings.controls
