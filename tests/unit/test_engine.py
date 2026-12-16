from threading import Event
import pytest
from autokeyboard.core.engine import Engine, State
from autokeyboard.core.ports import Target
from autokeyboard.models.config import Task, Controls, period


class Fake:
    t = 0
    fail = ""
    action = staticmethod(lambda: None)

    def __init__(self):
        self.events = []

    def now(self):
        return self.t

    def wait(self, cancel, seconds):
        self.t += seconds
        self.action()
        return cancel.is_set()

    def awake(self):
        return True

    def exists(self, target):
        return True

    def focused(self, target):
        return True

    def down(self, key, *, scan_code=False):
        self.scan_code = scan_code
        if self.fail == "down":
            raise OSError
        self.events.append(("down", self.t))

    def release(self):
        if self.events and self.events[-1][0] == "down":
            if self.fail == "up":
                raise OSError
            self.events.append(("up", self.t))


def run(fake, task=Task(delay=0, count=1), setup=None):
    engine = Engine(fake, fake, clock=fake)
    if setup:
        setup(engine)
    assert engine.start(task, Controls(), Target(1, 2) if task.mode == "target" else None)
    engine.thread.join(2)
    if engine.busy:
        engine.stop()
        pytest.fail("worker did not end")
    return engine


@pytest.mark.parametrize("args", [dict(hold=0), dict(interval=9), dict(interval=50),
    dict(count=-1), dict(count=True), dict(delay=-1), dict(key=117), dict(key=123),
    dict(interval=86400000), dict(mode="background"), dict(key=999), dict(hold=1.0)])
def test_invalid(args):
    with pytest.raises(ValueError):
        Task(**args).validate(Controls())


def test_bounds():
    assert period(23, 59, 59, 999) == 86399999
    Task(interval=10, hold=1).validate()
    for bad in [(24, 0, 0, 0), (0, 60, 0, 0), (0, 0, 60, 0), (0, 0, 0, 1000)]:
        with pytest.raises(ValueError):
            period(*bad)
    with pytest.raises(ValueError):
        Controls(117, 117, True).bindings()
    with pytest.raises(ValueError):
        Task(mode="target").ready(Controls(), None)


@pytest.mark.parametrize("n", [1, 100])
def test_count(n):
    fake = Fake()
    engine = run(fake, Task(count=n))
    assert engine.count == n and engine.state == State.STOPPED
    assert fake.events[0] == ("down", 3)
    assert fake.t == pytest.approx(3 + n - 1 + .05)


@pytest.mark.parametrize("when,expected", [("delay", 0), ("hold", 1), ("wait", 1), ("pause", 0)])
def test_cancel(when, expected):
    fake = Fake()
    fake.focused = lambda target: when != "pause"
    def setup(engine):
        def action():
            if when != "wait" or fake.t > .1:
                engine.stop()
        fake.action = action
    engine = run(fake, Task(count=0, delay=int(when == "delay"), mode="target"), setup)
    assert engine.count == expected and len(fake.events) == expected * 2
    assert engine.state == State.STOPPED


@pytest.mark.parametrize("failure", ["up", "down"])
def test_error(failure):
    fake = Fake()
    fake.fail = failure
    engine = run(fake)
    assert engine.state == State.ERROR and not engine.count
    assert engine.unsafe == (failure == "up")


def test_focus_and_close():
    fake = Fake()
    fake.focused = lambda t: fake.t < .01 or fake.t >= .4
    fake.exists = lambda t: fake.t < .7
    engine = run(fake, Task(delay=0, mode="target"))
    assert engine.error == "closed" and engine.count == 2
    assert fake.events[1][1] < .05 and .4 <= fake.events[2][1] < .5


def test_no_catchup():
    fake = Fake()
    def jump():
        if fake.t < .1:
            fake.t += 5
    fake.action = jump
    run(fake, Task(count=3, delay=0))
    assert fake.events[4][1] - fake.events[2][1] == pytest.approx(1)


def test_sleep():
    fake = Fake()
    fake.awake = lambda: fake.t < .02
    assert run(fake, Task(delay=0)).count == 1
    assert fake.events[-1][0] == "up"


def test_duplicate():
    fake = Fake()
    gate = Event()
    fake.action = lambda: gate.wait(1)
    engine = Engine(fake, fake, clock=fake)
    assert engine.start(Task(), Controls())
    assert not engine.start(Task(), Controls())
    engine.stop()
    gate.set()
    engine.shutdown()
    assert not fake.events


def test_cancel_during_focus_check():
    fake = Fake()
    def setup(engine):
        def focused(target):
            if engine.state == State.RUNNING:
                engine.stop()
            return True
        fake.focused = focused
    run(fake, Task(delay=0, mode="target", count=1), setup)
    assert fake.events == []


def test_release_retry():
    fake = Fake()
    attempts = []
    release = fake.release
    def transient():
        attempts.append(1)
        if len(attempts) == 1:
            raise OSError
        release()
    fake.release = transient
    engine = run(fake)
    assert engine.state == State.ERROR and not engine.unsafe
    assert len(attempts) == 2 and fake.events[-1][0] == "up"


@pytest.mark.parametrize("phase", ["countdown", "hold", "wait", "pause", "before"])
def test_emergency_stops_worker(phase):
    fake = Fake()
    fake.focused = lambda target: phase != "pause"
    when = {"countdown": .025, "hold": .02, "wait": .125, "pause": .025, "before": 0}[phase]
    def setup(engine):
        engine.emergency = lambda: fake.now() >= when
    engine = run(fake, Task(count=0, delay=int(phase == "countdown"), mode="target"), setup)
    assert engine.state == State.STOPPED
    assert fake.now() <= when + .011
    assert [event for event, _ in fake.events] == (["down", "up"] if phase in ("hold", "wait") else [])


@pytest.mark.parametrize("enabled", [True, False])
def test_input_mode(enabled):
    fake = Fake()
    engine = run(fake, Task(count=1, scan_code=enabled))
    assert engine.count == 1 and fake.scan_code is enabled
    assert [event for event, _ in fake.events] == ["down", "up"]
