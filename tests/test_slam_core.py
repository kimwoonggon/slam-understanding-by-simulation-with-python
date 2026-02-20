from __future__ import annotations

import math

from slam_understanding.core import (
    OccupancyGridMap,
    RobotPose,
    ScanSample,
    SimulatedLidar,
    WorldGrid,
)


def test_lidar_detects_expected_wall_distance() -> None:
    world = WorldGrid(width=20, height=20)
    world.set_obstacle(8, 5)
    lidar = SimulatedLidar(max_range=10.0, beam_count=4, step_size=1.0)
    pose = RobotPose(x=5.0, y=5.0, theta=0.0)

    scan = lidar.scan(world=world, pose=pose)

    forward = scan[0]
    assert math.isclose(forward.distance, 3.0, rel_tol=0.0, abs_tol=1e-6)
    assert forward.hit is True


def test_occupancy_grid_marks_free_and_hit_cells() -> None:
    slam_map = OccupancyGridMap(width=20, height=20)
    pose = RobotPose(x=5.0, y=5.0, theta=0.0)

    scan = [ScanSample(relative_angle=0.0, distance=3.0, hit=True)]
    slam_map.integrate_scan(pose=pose, scan=scan)

    assert slam_map.value_at(6, 5) == 0
    assert slam_map.value_at(7, 5) == 0
    assert slam_map.value_at(8, 5) == 100


def test_world_builder_adds_border_walls() -> None:
    world = WorldGrid.with_border_walls(width=12, height=10)

    for x in range(12):
        assert world.is_obstacle(x, 0)
        assert world.is_obstacle(x, 9)
    for y in range(10):
        assert world.is_obstacle(0, y)
        assert world.is_obstacle(11, y)
