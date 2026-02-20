from __future__ import annotations

from slam_understanding.app import apply_mouse_drag_to_pose
from slam_understanding.core import RobotPose, WorldGrid


def test_apply_mouse_drag_moves_pose_to_world_grid_cell() -> None:
    world = WorldGrid.with_border_walls(width=20, height=20)
    pose = RobotPose(x=3.0, y=3.0, theta=0.0)

    updated = apply_mouse_drag_to_pose(
        pose=pose,
        mouse_pos=(80, 40),
        panel_width=160,
        cell_size=8,
        world=world,
    )

    assert updated.x == 10.0
    assert updated.y == 5.0


def test_apply_mouse_drag_uses_map_panel_coordinates() -> None:
    world = WorldGrid.with_border_walls(width=20, height=20)
    pose = RobotPose(x=3.0, y=3.0, theta=0.0)

    updated = apply_mouse_drag_to_pose(
        pose=pose,
        mouse_pos=(200, 48),
        panel_width=160,
        cell_size=8,
        world=world,
    )

    assert updated.x == 5.0
    assert updated.y == 6.0


def test_apply_mouse_drag_does_not_move_into_obstacle() -> None:
    world = WorldGrid.with_border_walls(width=20, height=20)
    world.set_obstacle(10, 5)
    pose = RobotPose(x=3.0, y=3.0, theta=0.0)

    updated = apply_mouse_drag_to_pose(
        pose=pose,
        mouse_pos=(80, 40),
        panel_width=160,
        cell_size=8,
        world=world,
    )

    assert updated.x == 9.0
    assert updated.y == 5.0
