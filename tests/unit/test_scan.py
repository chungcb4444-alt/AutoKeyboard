import sys
import pytest

if sys.platform != "win32":
    pytest.skip("Windows only", allow_module_level=True)

from autokeyboard.services import windows as win


@pytest.fixture
def packets(monkeypatch):
    seen = []
    def fake_send(count, pointer, size):
        packet = pointer._obj
        event = packet.payload.keyboard
        assert count == 1 and size == 40 and packet.kind == 1
        seen.append((event.vk, event.scan, event.flags))
        return 1
    monkeypatch.setattr(win, "_send", fake_send)
    return seen


@pytest.mark.parametrize("mapped,flags", [(0x1e, 8), (0xe04b, 9)])
def test_pair(monkeypatch, packets, mapped, flags):
    def lookup(key, mode):
        assert mode == 4 and key == 65
        return mapped
    monkeypatch.setattr(win, "_map_key", lookup)
    adapter = win.KeyboardInput()
    adapter.down(65, scan_code=True)
    monkeypatch.setattr(win, "_map_key", lambda *_: 0)
    adapter.release()
    adapter.release()
    assert packets == [(0, mapped & 255, flags), (0, mapped & 255, flags | 2)]


@pytest.mark.parametrize("mapped", [0, 0xe11d])
def test_fail_closed(monkeypatch, packets, mapped):
    monkeypatch.setattr(win, "_map_key", lambda *_: mapped)
    adapter = win.KeyboardInput()
    with pytest.raises(ValueError):
        adapter.down(65, scan_code=True)
    adapter.release()
    assert not packets


def test_classic(packets):
    adapter = win.KeyboardInput()
    adapter.down(65)
    adapter.release()
    assert packets == [(65, 0, 0), (65, 0, 2)]


def test_windows_mapping():
    assert win.resolve_scan(65).code
    assert win.resolve_scan(37).extended



@pytest.mark.parametrize("navigation,number", [(37, 100), (38, 104), (45, 96), (46, 110)])
def test_navigation_and_numpad(navigation, number):
    assert win.resolve_scan(navigation).extended
    assert not win.resolve_scan(number).extended
