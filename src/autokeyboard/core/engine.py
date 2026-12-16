import time
from enum import StrEnum
from threading import Event, Lock, Thread
from autokeyboard.core.ports import Clock, InputAdapter, WindowAdapter


class State(StrEnum):
    READY = "ready"
    LISTENING = "listening"
    COUNTDOWN = "countdown"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


class SystemClock:
    now = staticmethod(time.monotonic)

    def wait(self, stop, seconds):
        return stop.wait(seconds)


class Halt(Exception):
    pass


class Engine:
    def __init__(self, keyboard: InputAdapter, windows: WindowAdapter,
                 changed=lambda: None, clock: Clock = SystemClock()):
        self.keyboard, self.windows = keyboard, windows
        self.changed, self.clock = changed, clock
        self.state = State.READY
        self.cancel = Event()
        self.emergency = None
        self.lock = Lock()
        self.thread = None
        self.count = self.elapsed = self.started = 0
        self.error = ""
        self.unsafe = False

    @property
    def busy(self):
        return self.thread is not None and self.thread.is_alive()

    def listen(self, enabled):
        if self.busy:
            return False
        self.state = State.LISTENING if enabled else State.READY
        self.changed()
        return True

    def start(self, task, controls, target=None):
        with self.lock:
            if self.busy or self.unsafe or self.state == State.LISTENING:
                return False
            task.ready(controls, target)
            self.cancel.clear()
            self.error = ""
            self.count = self.elapsed = 0
            self.started = self.clock.now()
            self.state = State.COUNTDOWN
            self.thread = Thread(target=self.run, args=(task, target))
            self.thread.start()
        self.changed()
        return True

    def stop(self):
        with self.lock:
            if self.busy and self.state not in (State.ERROR, State.STOPPED):
                self.cancel.set()
                self.state = State.STOPPING
        self.changed()

    def shutdown(self):
        self.stop()
        if self.thread:
            self.thread.join()
        self.keyboard.release()

    def transition(self, state):
        if self.cancel.is_set():
            raise Halt
        if self.state != state:
            self.state = state
            self.changed()

    def run(self, task, target):
        try:
            self.schedule(task, target)
        except Halt:
            pass
        except Exception:
            self.error = self.error or "input_error"
        finally:
            try:
                self.keyboard.release()
            except Exception:
                self.error = "release_error"
                self.unsafe = True
            with self.lock:
                self.elapsed = self.clock.now() - self.started
                self.state = State.ERROR if self.error else State.STOPPED
            self.changed()

    def wait(self, seconds):
        if not self.emergency:
            return self.clock.wait(self.cancel, seconds)
        deadline = self.clock.now() + seconds
        while True:
            if self.cancel.is_set() or self.emergency():
                return True
            left = deadline - self.clock.now()
            if left <= 0:
                return False
            if self.clock.wait(self.cancel, min(left, .010)):
                return True

    def guard(self, target):
        if self.cancel.is_set() or (self.emergency and self.emergency()) or not self.windows.awake():
            raise Halt
        if target and not self.windows.exists(target):
            self.error = "closed"
            raise Halt
        return not target or self.windows.focused(target)

    def until(self, deadline, target, focus=True):
        while True:
            if not self.guard(target) and focus:
                return False
            left = deadline - self.clock.now()
            if left <= 0:
                return True
            if self.wait(min(left, .015 if target else .05)):
                raise Halt

    def schedule(self, task, target):
        now = self.clock.now
        self.until(self.started + task.delay, target, False)
        while True:
            while not self.guard(target):
                self.transition(State.PAUSED)
                if self.wait(.05):
                    raise Halt
            self.transition(State.RUNNING)
            if not self.guard(target):
                continue
            at = now()
            if self.cancel.is_set():
                raise Halt
            try:
                self.keyboard.down(task.key, scan_code=task.scan_code)
            except ValueError:
                self.error = "unsupported"
                raise
            try:
                focused = self.until(at + task.hold / 1000, target)
            finally:
                self.keyboard.release()
                self.count += 1
            if self.count == task.count:
                return
            if focused:
                deadline = at + task.interval / 1000
                if now() > deadline:
                    deadline = now() + task.interval / 1000
                self.until(deadline, target)
