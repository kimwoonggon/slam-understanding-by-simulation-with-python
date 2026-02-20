from __future__ import annotations

import math

import pygame

from .core import FREE, OCCUPIED, UNKNOWN, OccupancyGridMap, RobotPose, ScanSample, WorldGrid

PALETTE: dict[str, tuple[int, int, int]] = {
    "background": (0, 0, 0),
    "world_obstacle": (150, 150, 150),
    "map_obstacle": (80, 80, 80),
    "laser": (255, 0, 0),
    "hit": (0, 255, 0),
    "robot": (0, 220, 0),
    "button_bg": (40, 40, 40),
    "button_text": (0, 255, 0),
}


def draw_map(
    surface: pygame.Surface,
    grid: OccupancyGridMap,
    offset_x: int,
    cell_size: int,
) -> None:
    """Draw reconstructed occupancy map on the right panel.

    Args:
        surface (pygame.Surface): Target render surface.
        grid (OccupancyGridMap): Reconstructed occupancy grid.
        offset_x (int): X offset of the right panel in pixels.
        cell_size (int): Pixel size per grid cell.

    Returns:
        None: Draws directly to ``surface``.
    """
    values = grid.as_numpy()
    height, width = values.shape
    colors = {
        UNKNOWN: PALETTE["background"],
        FREE: PALETTE["background"],
        OCCUPIED: PALETTE["map_obstacle"],
    }

    for y in range(height):
        for x in range(width):
            color = colors.get(int(values[y, x]), PALETTE["background"])
            rect = pygame.Rect(offset_x + x * cell_size, y * cell_size, cell_size, cell_size)
            pygame.draw.rect(surface, color, rect)


def draw_world(surface: pygame.Surface, world: WorldGrid, offset_x: int, cell_size: int) -> None:
    """Draw world obstacle layout on the left panel.

    Args:
        surface (pygame.Surface): Target render surface.
        world (WorldGrid): Ground-truth world grid.
        offset_x (int): X offset of the panel in pixels.
        cell_size (int): Pixel size per grid cell.

    Returns:
        None: Draws directly to ``surface``.
    """
    obstacles = world.obstacle_grid()
    height, width = obstacles.shape
    for y in range(height):
        for x in range(width):
            color = PALETTE["world_obstacle"] if obstacles[y, x] else PALETTE["background"]
            rect = pygame.Rect(offset_x + x * cell_size, y * cell_size, cell_size, cell_size)
            pygame.draw.rect(surface, color, rect)


def scan_samples_to_pixels(
    pose: RobotPose,
    scan: list[ScanSample],
    cell_size: int,
    offset_x: int,
) -> list[tuple[tuple[int, int], tuple[int, int], bool]]:
    """Convert scan samples into renderable pixel-space rays.

    Args:
        pose (RobotPose): Robot pose for this scan.
        scan (list[ScanSample]): Lidar samples to convert.
        cell_size (int): Pixel size per grid cell.
        offset_x (int): X offset for the target panel.

    Returns:
        list[tuple[tuple[int, int], tuple[int, int], bool]]:
            Ray list as ``(start_pixel, end_pixel, hit)`` tuples.
    """
    origin = (int(pose.x * cell_size) + offset_x, int(pose.y * cell_size))
    output: list[tuple[tuple[int, int], tuple[int, int], bool]] = []
    for sample in scan:
        absolute_angle = pose.theta + sample.relative_angle
        end_x = int((pose.x + math.cos(absolute_angle) * sample.distance) * cell_size) + offset_x
        end_y = int((pose.y + math.sin(absolute_angle) * sample.distance) * cell_size)
        output.append((origin, (end_x, end_y), sample.hit))
    return output


def update_hit_point_history(
    history: set[tuple[int, int]], current_hits: set[tuple[int, int]], accumulate: bool
) -> set[tuple[int, int]]:
    """Update green hit-point storage for rendering.

    Args:
        history (set[tuple[int, int]]): Existing hit points.
        current_hits (set[tuple[int, int]]): Hits from current frame.
        accumulate (bool): Whether to accumulate across frames.

    Returns:
        set[tuple[int, int]]: Updated hit points for next render.
    """
    if accumulate:
        return history | current_hits
    return set(current_hits)
