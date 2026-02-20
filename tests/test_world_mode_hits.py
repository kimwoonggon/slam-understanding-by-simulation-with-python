from __future__ import annotations

from slam_understanding.app import update_world_hit_history


def test_world_hit_history_never_accumulates() -> None:
    history = {(1, 1)}
    current_hits = {(2, 2), (3, 3)}

    updated = update_world_hit_history(history=history, current_hits=current_hits)

    assert updated == current_hits
