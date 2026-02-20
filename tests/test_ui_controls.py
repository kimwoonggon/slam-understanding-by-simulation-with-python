from __future__ import annotations

from slam_understanding.ui_controls import UIControls, create_ui_controls


def test_create_ui_controls_places_buttons_on_map_panel() -> None:
    controls = create_ui_controls(panel_width=960, window_height=640)

    assert isinstance(controls, UIControls)
    assert controls.reset.left >= 960
    assert controls.toggle_world.left >= 960
    assert controls.accumulate.left >= 960
