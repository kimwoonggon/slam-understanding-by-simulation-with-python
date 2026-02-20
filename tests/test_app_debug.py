from __future__ import annotations

from slam_understanding.app import format_click_debug_output


def test_format_click_debug_output_for_world_panel() -> None:
    message = format_click_debug_output(mouse_pos=(80, 40), panel_width=960, cell_size=8)

    assert message == "click panel=world pixel=(80,40) grid=(10,5)"


def test_format_click_debug_output_for_map_panel() -> None:
    message = format_click_debug_output(mouse_pos=(1040, 80), panel_width=960, cell_size=8)

    assert message == "click panel=map pixel=(1040,80) grid=(10,10)"
