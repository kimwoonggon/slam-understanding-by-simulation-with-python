from __future__ import annotations

import pygame

from slam_understanding.app import (
    create_accumulate_button_rect,
    create_toggle_world_button_rect,
    should_reset_from_event,
    update_hit_point_history,
)


def test_should_reset_from_event_on_i_key() -> None:
    event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_i)

    assert should_reset_from_event(event=event, reset_button_rect=pygame.Rect(0, 0, 10, 10))


def test_should_reset_from_event_on_button_click() -> None:
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(15, 15))

    assert should_reset_from_event(event=event, reset_button_rect=pygame.Rect(10, 10, 30, 30))


def test_button_rects_are_on_map_panel() -> None:
    toggle_world = create_toggle_world_button_rect(panel_width=960, window_height=640)
    accumulate = create_accumulate_button_rect(panel_width=960, window_height=640)

    assert toggle_world.left >= 960
    assert accumulate.left >= 960


def test_update_hit_point_history_accumulates_or_replaces() -> None:
    history: set[tuple[int, int]] = {(1, 1)}
    current = {(2, 2), (3, 3)}

    replaced = update_hit_point_history(history=history, current_hits=current, accumulate=False)
    accumulated = update_hit_point_history(history=history, current_hits=current, accumulate=True)

    assert replaced == current
    assert accumulated == {(1, 1), (2, 2), (3, 3)}
