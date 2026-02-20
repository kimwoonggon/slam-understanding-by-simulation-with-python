from __future__ import annotations

from slam_understanding.app import DEFAULT_SHOW_WORLD_MAP, apply_mouse_drag_to_pose
from slam_understanding.core import RobotPose, WorldGrid


def test_world_off_is_default() -> None:
    assert DEFAULT_SHOW_WORLD_MAP is False


def test_mouse_drag_does_not_cross_wall_barrier() -> None:
    world = WorldGrid(width=20, height=20)
    world.add_rectangle(x=5, y=0, width=1, height=20)
    pose = RobotPose(x=3.0, y=10.0, theta=0.0)

    # Target grid x=8, y=10 on world panel (cell size 8)
    updated = apply_mouse_drag_to_pose(
        pose=pose,
        mouse_pos=(64, 80),
        panel_width=160,
        cell_size=8,
        world=world,
    )

    assert updated.x == 4.0
    assert updated.y == 10.0
