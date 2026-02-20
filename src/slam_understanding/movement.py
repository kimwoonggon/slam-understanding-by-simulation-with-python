from __future__ import annotations

import math

import pygame

from .core import RobotPose, WorldGrid


def handle_motion(keys: pygame.key.ScancodeWrapper, pose: RobotPose, speed: float) -> RobotPose:
    """Update robot pose from keyboard input.

    Args:
        keys (pygame.key.ScancodeWrapper): Current keyboard state.
        pose (RobotPose): Current robot pose.
        speed (float): Movement step per frame.

    Returns:
        RobotPose: Updated pose after applying keyboard movement.
    """
    vx = 0.0
    vy = 0.0
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        vy -= speed
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        vy += speed
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        vx -= speed
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        vx += speed

    if vx == 0.0 and vy == 0.0:
        return pose

    theta = math.atan2(vy, vx)
    return RobotPose(x=pose.x + vx, y=pose.y + vy, theta=theta)


def format_click_debug_output(
    mouse_pos: tuple[int, int], panel_width: int, cell_size: int
) -> str:
    """Format debug text for a click position.

    Args:
        mouse_pos (tuple[int, int]): Mouse position in screen pixels.
        panel_width (int): Width of one panel in pixels.
        cell_size (int): Pixel size per grid cell.

    Returns:
        str: Debug message containing panel, pixel, and grid coordinates.
    """
    pixel_x, pixel_y = mouse_pos
    if pixel_x < panel_width:
        panel = "world"
        grid_x = pixel_x // cell_size
    else:
        panel = "map"
        grid_x = (pixel_x - panel_width) // cell_size
    grid_y = pixel_y // cell_size
    return f"click panel={panel} pixel=({pixel_x},{pixel_y}) grid=({grid_x},{grid_y})"


def mouse_pos_to_grid(
    mouse_pos: tuple[int, int], panel_width: int, cell_size: int
) -> tuple[int, int]:
    """Convert mouse pixel position to panel-local grid coordinates.

    Args:
        mouse_pos (tuple[int, int]): Mouse position in screen pixels.
        panel_width (int): Width of one panel in pixels.
        cell_size (int): Pixel size per grid cell.

    Returns:
        tuple[int, int]: Converted ``(grid_x, grid_y)`` coordinates.
    """
    pixel_x, pixel_y = mouse_pos
    if pixel_x < panel_width:
        grid_x = pixel_x // cell_size
    else:
        grid_x = (pixel_x - panel_width) // cell_size
    grid_y = pixel_y // cell_size
    return grid_x, grid_y


def apply_mouse_drag_to_pose(
    pose: RobotPose,
    mouse_pos: tuple[int, int],
    panel_width: int,
    cell_size: int,
    world: WorldGrid,
) -> RobotPose:
    """Move robot along mouse-drag path with wall collision checks.

    Args:
        pose (RobotPose): Current robot pose.
        mouse_pos (tuple[int, int]): Current mouse position in pixels.
        panel_width (int): Width of one panel in pixels.
        cell_size (int): Pixel size per grid cell.
        world (WorldGrid): Collision source world.

    Returns:
        RobotPose: New pose at the furthest reachable free cell.
    """
    target_x, target_y = mouse_pos_to_grid(
        mouse_pos=mouse_pos, panel_width=panel_width, cell_size=cell_size
    )
    start_x = int(pose.x)
    start_y = int(pose.y)

    max_delta = max(abs(target_x - start_x), abs(target_y - start_y))
    if max_delta == 0:
        return pose

    last_free_x = start_x
    last_free_y = start_y
    for step in range(1, max_delta + 1):
        t = step / max_delta
        probe_x = int(round(start_x + (target_x - start_x) * t))
        probe_y = int(round(start_y + (target_y - start_y) * t))
        if world.is_obstacle(probe_x, probe_y):
            break
        last_free_x = probe_x
        last_free_y = probe_y

    return RobotPose(x=float(last_free_x), y=float(last_free_y), theta=pose.theta)
