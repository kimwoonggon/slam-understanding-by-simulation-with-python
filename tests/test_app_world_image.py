from __future__ import annotations

import pygame
import pytest

from slam_understanding.app import build_world_from_image


def test_build_world_from_image_marks_black_pixels_as_obstacles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    surface = pygame.Surface((3, 2))
    surface.fill((255, 255, 255))
    surface.set_at((1, 0), (0, 0, 0))
    surface.set_at((2, 1), (5, 5, 5))

    monkeypatch.setattr(pygame.image, "load", lambda _path: surface)

    world = build_world_from_image(image_path="assets/maze.png", width=3, height=2)

    assert world.is_obstacle(1, 0)
    assert world.is_obstacle(2, 1)
    assert not world.is_obstacle(0, 0)
