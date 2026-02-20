from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

UNKNOWN = -1
FREE = 0
OCCUPIED = 100


@dataclass(frozen=True)
class RobotPose:
    """Robot pose represented in grid coordinates.

    Attributes:
        x (float): Robot x position in grid units.
        y (float): Robot y position in grid units.
        theta (float): Robot heading in radians.
    """

    x: float
    y: float
    theta: float


@dataclass(frozen=True)
class ScanSample:
    """Single lidar beam measurement.

    Attributes:
        relative_angle (float): Beam angle relative to robot heading, in radians.
        distance (float): Measured distance along the beam in grid units.
        hit (bool): Whether the beam intersected an obstacle.
    """

    relative_angle: float
    distance: float
    hit: bool


class WorldGrid:
    """Boolean obstacle grid used as the ground-truth environment.

    Attributes:
        width (int): Number of columns in the grid.
        height (int): Number of rows in the grid.
    """

    def __init__(self, width: int, height: int) -> None:
        """Create an empty world grid.

        Args:
            width (int): Grid width in cells.
            height (int): Grid height in cells.

        Returns:
            None: Initializes an empty obstacle grid.
        """
        self.width = width
        self.height = height
        self._obstacles = np.zeros((height, width), dtype=np.bool_)

    @classmethod
    def with_border_walls(cls, width: int, height: int) -> "WorldGrid":
        """Create a world that has walls on all outer borders.

        Args:
            width (int): Grid width in cells.
            height (int): Grid height in cells.

        Returns:
            WorldGrid: A new world with border cells marked as obstacles.
        """
        world = cls(width=width, height=height)
        world._obstacles[0, :] = True
        world._obstacles[height - 1, :] = True
        world._obstacles[:, 0] = True
        world._obstacles[:, width - 1] = True
        return world

    def in_bounds(self, x: int, y: int) -> bool:
        """Check whether a coordinate lies inside the grid.

        Args:
            x (int): X coordinate in grid cells.
            y (int): Y coordinate in grid cells.

        Returns:
            bool: ``True`` if coordinate is inside bounds, otherwise ``False``.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def set_obstacle(self, x: int, y: int) -> None:
        """Mark a single cell as an obstacle.

        Args:
            x (int): X coordinate in grid cells.
            y (int): Y coordinate in grid cells.

        Returns:
            None: Updates the obstacle map if the coordinate is valid.
        """
        if self.in_bounds(x, y):
            self._obstacles[y, x] = True

    def add_rectangle(self, x: int, y: int, width: int, height: int) -> None:
        """Mark a rectangular area as obstacles.

        Args:
            x (int): Left coordinate of the rectangle.
            y (int): Top coordinate of the rectangle.
            width (int): Rectangle width in cells.
            height (int): Rectangle height in cells.

        Returns:
            None: Updates obstacle cells, clipped to world bounds.
        """
        x_end = min(self.width, x + width)
        y_end = min(self.height, y + height)
        self._obstacles[max(y, 0) : y_end, max(x, 0) : x_end] = True

    def is_obstacle(self, x: int, y: int) -> bool:
        """Return whether a cell is blocked.

        Args:
            x (int): X coordinate in grid cells.
            y (int): Y coordinate in grid cells.

        Returns:
            bool: ``True`` for obstacle cells and out-of-bounds coordinates.
        """
        if not self.in_bounds(x, y):
            return True
        return bool(self._obstacles[y, x])

    def obstacle_grid(self) -> NDArray[np.bool_]:
        """Get a copy of the obstacle grid.

        Args:
            None

        Returns:
            NDArray[np.bool_]: Boolean matrix where ``True`` means obstacle.
        """
        return self._obstacles.copy()


class SimulatedLidar:
    """Simple ray-march lidar simulator operating on ``WorldGrid``.

    Attributes:
        max_range (float): Maximum sensing distance in grid units.
        beam_count (int): Number of beams per full scan.
        step_size (float): March step used by each beam.
    """

    def __init__(self, max_range: float, beam_count: int, step_size: float = 1.0) -> None:
        """Initialize lidar configuration.

        Args:
            max_range (float): Maximum sensing distance.
            beam_count (int): Number of beams emitted per scan.
            step_size (float): Distance increment while ray marching.

        Returns:
            None: Stores lidar configuration.
        """
        self.max_range = max_range
        self.beam_count = beam_count
        self.step_size = step_size

    def scan(self, world: WorldGrid, pose: RobotPose) -> list[ScanSample]:
        """Perform one full 360-degree scan.

        Args:
            world (WorldGrid): Environment to scan.
            pose (RobotPose): Current robot pose.

        Returns:
            list[ScanSample]: One sample per beam with distance and hit data.
        """
        samples: list[ScanSample] = []
        for beam_idx in range(self.beam_count):
            relative_angle = (2.0 * math.pi * beam_idx) / float(self.beam_count)
            absolute_angle = pose.theta + relative_angle
            distance, hit = self._cast_beam(world=world, pose=pose, angle=absolute_angle)
            samples.append(
                ScanSample(relative_angle=relative_angle, distance=distance, hit=hit)
            )
        return samples

    def _cast_beam(self, world: WorldGrid, pose: RobotPose, angle: float) -> tuple[float, bool]:
        """Ray-march one beam until hit or max range.

        Args:
            world (WorldGrid): Environment being scanned.
            pose (RobotPose): Robot origin pose.
            angle (float): Absolute beam angle in radians.

        Returns:
            tuple[float, bool]: Measured distance and hit flag.
        """
        distance = self.step_size
        while distance <= self.max_range:
            x = int(pose.x + math.cos(angle) * distance)
            y = int(pose.y + math.sin(angle) * distance)
            if world.is_obstacle(x, y):
                return distance, True
            distance += self.step_size
        return self.max_range, False


class OccupancyGridMap:
    """Occupancy grid map updated from lidar scans.

    Attributes:
        width (int): Number of columns in the map.
        height (int): Number of rows in the map.
    """

    def __init__(self, width: int, height: int) -> None:
        """Create an occupancy grid initialized to unknown.

        Args:
            width (int): Grid width in cells.
            height (int): Grid height in cells.

        Returns:
            None: Initializes map with unknown values.
        """
        self.width = width
        self.height = height
        self._grid = np.full((height, width), fill_value=UNKNOWN, dtype=np.int16)

    def value_at(self, x: int, y: int) -> int:
        """Read occupancy value at a coordinate.

        Args:
            x (int): X coordinate in grid cells.
            y (int): Y coordinate in grid cells.

        Returns:
            int: Occupancy value (UNKNOWN, FREE, or OCCUPIED).
        """
        return int(self._grid[y, x])

    def integrate_scan(self, pose: RobotPose, scan: list[ScanSample]) -> None:
        """Fuse one lidar scan into the occupancy map.

        Args:
            pose (RobotPose): Robot pose at scan time.
            scan (list[ScanSample]): Beam samples to integrate.

        Returns:
            None: Updates map free and occupied cells in place.
        """
        start = (int(pose.x), int(pose.y))
        for sample in scan:
            angle = pose.theta + sample.relative_angle
            end_x = int(pose.x + math.cos(angle) * sample.distance)
            end_y = int(pose.y + math.sin(angle) * sample.distance)
            ray = _bresenham(start=start, end=(end_x, end_y))

            free_cells = ray[1:-1] if sample.hit else ray[1:]
            for x, y in free_cells:
                if 0 <= x < self.width and 0 <= y < self.height:
                    self._grid[y, x] = FREE

            if sample.hit and 0 <= end_x < self.width and 0 <= end_y < self.height:
                self._grid[end_y, end_x] = OCCUPIED

    def as_numpy(self) -> NDArray[np.int16]:
        """Return a copy of the occupancy matrix.

        Args:
            None

        Returns:
            NDArray[np.int16]: Matrix of occupancy values.
        """
        return self._grid.copy()


def _bresenham(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    """Compute integer line cells using Bresenham algorithm.

    Args:
        start (tuple[int, int]): Start coordinate.
        end (tuple[int, int]): End coordinate.

    Returns:
        list[tuple[int, int]]: Ordered list of grid cells on the line.
    """
    x0, y0 = start
    x1, y1 = end

    points: list[tuple[int, int]] = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    x_step = 1 if x0 < x1 else -1
    y_step = 1 if y0 < y1 else -1

    err = dx - dy
    while True:
        points.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        err_twice = 2 * err
        if err_twice > -dy:
            err -= dy
            x0 += x_step
        if err_twice < dx:
            err += dx
            y0 += y_step
    return points
