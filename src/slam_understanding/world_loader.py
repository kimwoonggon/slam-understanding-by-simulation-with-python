from __future__ import annotations

import pygame

from .core import WorldGrid


def build_demo_world(width: int, height: int) -> WorldGrid:
    """Build a fallback demo world.

    Args:
        width (int): World width in grid cells.
        height (int): World height in grid cells.

    Returns:
        WorldGrid: Demo world with border walls and internal obstacles.
    """
    world = WorldGrid.with_border_walls(width=width, height=height)
    world.add_rectangle(20, 12, 15, 3)
    world.add_rectangle(60, 18, 10, 18)
    world.add_rectangle(35, 45, 30, 4)
    world.add_rectangle(80, 55, 18, 10)
    return world


def build_world_from_image(image_path: str, width: int, height: int) -> WorldGrid:
    """Build a world grid from a map image.

    Args:
        image_path (str): Path to the source image file.
        width (int): Target world width in grid cells.
        height (int): Target world height in grid cells.

    Returns:
        WorldGrid: World where dark pixels are converted to obstacles.
    """
    surface = pygame.image.load(image_path)
    if surface.get_width() != width or surface.get_height() != height:
        surface = pygame.transform.scale(surface, (width, height))

    world = WorldGrid(width=width, height=height)
    for y in range(height):
        for x in range(width):
            color = surface.get_at((x, y))
            if color.r < 32 and color.g < 32 and color.b < 32:
                world.set_obstacle(x, y)
    return world
