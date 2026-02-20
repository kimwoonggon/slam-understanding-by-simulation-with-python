from __future__ import annotations

from slam_understanding.audio import SoundController


class DummySound:
    def __init__(self) -> None:
        self.play_calls: list[int] = []
        self.stop_calls = 0

    def play(self, loops: int = 0) -> None:
        self.play_calls.append(loops)

    def stop(self) -> None:
        self.stop_calls += 1


def test_scan_loop_starts_once_and_stops() -> None:
    scan = DummySound()
    collision = DummySound()
    ctrl = SoundController(
        scan_sound=scan,
        collision_sound=collision,
        enabled=True,
        time_fn=lambda: 0.0,
        collision_cooldown=0.2,
    )

    ctrl.update_scan(active=True)
    ctrl.update_scan(active=True)
    ctrl.update_scan(active=False)

    assert scan.play_calls == [-1]
    assert scan.stop_calls == 1


def test_collision_sound_uses_cooldown() -> None:
    scan = DummySound()
    collision = DummySound()
    now = {"t": 0.0}

    ctrl = SoundController(
        scan_sound=scan,
        collision_sound=collision,
        enabled=True,
        time_fn=lambda: now["t"],
        collision_cooldown=0.2,
    )

    ctrl.play_collision()
    ctrl.play_collision()
    now["t"] = 0.25
    ctrl.play_collision()

    assert collision.play_calls == [0, 0]
