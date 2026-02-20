from __future__ import annotations

import math

from slam_understanding.app import PALETTE, scan_samples_to_pixels
from slam_understanding.core import RobotPose, ScanSample


def test_palette_uses_black_background_and_reference_colors() -> None:
    assert PALETTE["background"] == (0, 0, 0)
    assert PALETTE["laser"] == (255, 0, 0)
    assert PALETTE["hit"] == (0, 255, 0)


def test_scan_samples_to_pixels_returns_expected_endpoints() -> None:
    pose = RobotPose(x=5.0, y=5.0, theta=0.0)
    scan = [
        ScanSample(relative_angle=0.0, distance=3.0, hit=True),
        ScanSample(relative_angle=math.pi / 2.0, distance=2.0, hit=True),
    ]

    points = scan_samples_to_pixels(pose=pose, scan=scan, cell_size=8, offset_x=0)

    assert points[0] == ((40, 40), (64, 40), True)
    assert points[1] == ((40, 40), (40, 56), True)
