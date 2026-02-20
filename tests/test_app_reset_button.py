from __future__ import annotations

import pygame

from slam_understanding.app import (
    create_reset_button_rect,
    is_reset_button_click,
    reset_slam_map,
)
from slam_understanding.core import OCCUPIED, UNKNOWN, OccupancyGridMap, RobotPose, ScanSample


def test_create_reset_button_rect_places_button_on_map_panel() -> None:
    rect = create_reset_button_rect(panel_width=960, window_height=640)

    assert rect.left >= 960
    assert rect.top >= 8


def test_is_reset_button_click_detects_inside_point() -> None:
    rect = pygame.Rect(10, 20, 120, 36)

    assert is_reset_button_click(mouse_pos=(50, 40), button_rect=rect)
    assert not is_reset_button_click(mouse_pos=(5, 5), button_rect=rect)


def test_reset_slam_map_clears_reconstructed_state() -> None:
    slam_map = OccupancyGridMap(width=20, height=20)
    pose = RobotPose(x=5.0, y=5.0, theta=0.0)
    slam_map.integrate_scan(
        pose=pose, scan=[ScanSample(relative_angle=0.0, distance=3.0, hit=True)]
    )
    assert slam_map.value_at(8, 5) == OCCUPIED

    reset_map = reset_slam_map(width=20, height=20)

    assert reset_map.value_at(8, 5) == UNKNOWN
