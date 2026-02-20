from __future__ import annotations

from slam_understanding.app import compute_view_layout


def test_compute_view_layout_world_off_uses_single_panel() -> None:
    window_size, map_offset = compute_view_layout(
        show_world_map=False, world_width=120, world_height=80, cell_size=8
    )

    assert window_size == (960, 640)
    assert map_offset == 0


def test_compute_view_layout_world_on_keeps_single_panel_overlay_mode() -> None:
    window_size, map_offset = compute_view_layout(
        show_world_map=True, world_width=120, world_height=80, cell_size=8
    )

    assert window_size == (960, 640)
    assert map_offset == 0
