from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class UIControls:
    """Container for app button rectangles.

    Attributes:
        reset (pygame.Rect): Rectangle for map reset button.
        toggle_world (pygame.Rect): Rectangle for world visibility toggle button.
        accumulate (pygame.Rect): Rectangle for accumulation mode button.
    """

    reset: pygame.Rect
    toggle_world: pygame.Rect
    accumulate: pygame.Rect


def create_reset_button_rect(panel_width: int, window_height: int) -> pygame.Rect:
    """Create rectangle for the reset button.

    Args:
        panel_width (int): Width of one panel in pixels.
        window_height (int): Window height in pixels.

    Returns:
        pygame.Rect: Screen-space rectangle for reset control.
    """
    button_width = 160
    button_height = 36
    margin = 10
    left = panel_width * 2 - button_width - margin
    top = min(margin, max(0, window_height - button_height - margin))
    return pygame.Rect(left, top, button_width, button_height)


def create_toggle_world_button_rect(panel_width: int, window_height: int) -> pygame.Rect:
    """Create rectangle for world visibility toggle button.

    Args:
        panel_width (int): Width of one panel in pixels.
        window_height (int): Window height in pixels.

    Returns:
        pygame.Rect: Screen-space rectangle for world toggle control.
    """
    button_width = 160
    button_height = 36
    margin = 10
    left = panel_width * 2 - button_width - margin
    top = min(margin + button_height + 8, max(0, window_height - button_height - margin))
    return pygame.Rect(left, top, button_width, button_height)


def create_accumulate_button_rect(panel_width: int, window_height: int) -> pygame.Rect:
    """Create rectangle for green-hit accumulation mode button.

    Args:
        panel_width (int): Width of one panel in pixels.
        window_height (int): Window height in pixels.

    Returns:
        pygame.Rect: Screen-space rectangle for accumulate toggle control.
    """
    button_width = 160
    button_height = 36
    margin = 10
    left = panel_width * 2 - button_width - margin
    top = min(margin + (button_height + 8) * 2, max(0, window_height - button_height - margin))
    return pygame.Rect(left, top, button_width, button_height)


def create_ui_controls(panel_width: int, window_height: int) -> UIControls:
    """Create grouped UI button rectangles.

    Args:
        panel_width (int): Width of one panel in pixels.
        window_height (int): Total window height in pixels.

    Returns:
        UIControls: Dataclass containing all button rectangles.
    """
    return UIControls(
        reset=create_reset_button_rect(panel_width=panel_width, window_height=window_height),
        toggle_world=create_toggle_world_button_rect(
            panel_width=panel_width, window_height=window_height
        ),
        accumulate=create_accumulate_button_rect(
            panel_width=panel_width, window_height=window_height
        ),
    )


def create_ui_controls_for_window(window_width: int, window_height: int) -> UIControls:
    """Create grouped UI controls aligned to the active window width.

    Args:
        window_width (int): Current window width in pixels.
        window_height (int): Current window height in pixels.

    Returns:
        UIControls: Dataclass containing all button rectangles.
    """
    button_width = 160
    button_height = 36
    margin = 10
    left = window_width - button_width - margin

    reset = pygame.Rect(left, margin, button_width, button_height)
    toggle_world = pygame.Rect(left, margin + button_height + 8, button_width, button_height)
    accumulate = pygame.Rect(left, margin + (button_height + 8) * 2, button_width, button_height)
    return UIControls(reset=reset, toggle_world=toggle_world, accumulate=accumulate)


def is_reset_button_click(mouse_pos: tuple[int, int], button_rect: pygame.Rect) -> bool:
    """Check whether a click is inside the reset button.

    Args:
        mouse_pos (tuple[int, int]): Click position in screen pixels.
        button_rect (pygame.Rect): Reset button bounds.

    Returns:
        bool: ``True`` if click is within button bounds.
    """
    return button_rect.collidepoint(mouse_pos)


def should_reset_from_event(event: pygame.event.Event, reset_button_rect: pygame.Rect) -> bool:
    """Determine whether input event should trigger map reset.

    Args:
        event (pygame.event.Event): Input event from pygame.
        reset_button_rect (pygame.Rect): Reset button bounds.

    Returns:
        bool: ``True`` for ``I`` key reset or reset button click.
    """
    if event.type == pygame.KEYDOWN and event.key == pygame.K_i:
        return True
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        return is_reset_button_click(mouse_pos=event.pos, button_rect=reset_button_rect)
    return False


def draw_button(
    surface: pygame.Surface,
    button_rect: pygame.Rect,
    font: pygame.font.Font,
    label_text: str,
    bg_color: tuple[int, int, int],
    text_color: tuple[int, int, int],
) -> None:
    """Render a single UI button.

    Args:
        surface (pygame.Surface): Target render surface.
        button_rect (pygame.Rect): Button bounds.
        font (pygame.font.Font): Font used for label text.
        label_text (str): Text to display in the button.
        bg_color (tuple[int, int, int]): Fill color.
        text_color (tuple[int, int, int]): Border and text color.

    Returns:
        None: Draws button directly on ``surface``.
    """
    pygame.draw.rect(surface, bg_color, button_rect, border_radius=4)
    pygame.draw.rect(surface, text_color, button_rect, width=1, border_radius=4)
    label = font.render(label_text, True, text_color)
    label_rect = label.get_rect(center=button_rect.center)
    surface.blit(label, label_rect)
