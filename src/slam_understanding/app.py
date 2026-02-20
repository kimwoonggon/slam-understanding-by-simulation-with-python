from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import pygame

from .audio import load_sound_controller
from .core import OccupancyGridMap, RobotPose, SimulatedLidar
from .movement import (
    apply_mouse_drag_to_pose,
    format_click_debug_output,
    handle_motion,
    mouse_pos_to_grid,
)
from .rendering import (
    PALETTE,
    draw_map,
    draw_world,
    scan_samples_to_pixels,
    update_hit_point_history,
)
from .ui_controls import (
    create_accumulate_button_rect,
    create_reset_button_rect,
    create_toggle_world_button_rect,
    create_ui_controls_for_window,
    draw_button,
    is_reset_button_click,
    should_reset_from_event,
)
from .world_loader import build_demo_world, build_world_from_image

DEFAULT_SHOW_WORLD_MAP = False

__all__ = [
    "DEFAULT_SHOW_WORLD_MAP",
    "PALETTE",
    "apply_mouse_drag_to_pose",
    "build_world_from_image",
    "compute_view_layout",
    "create_accumulate_button_rect",
    "create_reset_button_rect",
    "create_toggle_world_button_rect",
    "format_click_debug_output",
    "is_reset_button_click",
    "main",
    "reset_slam_map",
    "scan_samples_to_pixels",
    "should_reset_from_event",
    "update_hit_point_history",
    "update_world_hit_history",
]


def compute_view_layout(
    show_world_map: bool, world_width: int, world_height: int, cell_size: int
) -> tuple[tuple[int, int], int]:
    """Compute window size and map x-offset.

    Args:
        show_world_map (bool): Whether world mode is active.
        world_width (int): World width in grid cells.
        world_height (int): World height in grid cells.
        cell_size (int): Pixel size per grid cell.

    Returns:
        tuple[tuple[int, int], int]: ``((window_width, window_height), map_offset_x)``.
    """
    _ = show_world_map
    panel_width = world_width * cell_size
    window_width = panel_width
    window_height = world_height * cell_size
    map_offset_x = 0
    return (window_width, window_height), map_offset_x


def reset_slam_map(width: int, height: int) -> OccupancyGridMap:
    """Create a fresh reconstructed occupancy map.

    Args:
        width (int): Map width in grid cells.
        height (int): Map height in grid cells.

    Returns:
        OccupancyGridMap: Newly initialized map with unknown cells.
    """
    return OccupancyGridMap(width=width, height=height)


def update_world_hit_history(
    history: set[tuple[int, int]], current_hits: set[tuple[int, int]]
) -> set[tuple[int, int]]:
    """Return world-mode green hits without accumulation.

    Args:
        history (set[tuple[int, int]]): Previous world hit history.
        current_hits (set[tuple[int, int]]): Current-frame world hits.

    Returns:
        set[tuple[int, int]]: Current-frame hits only.
    """
    _ = history
    return set(current_hits)


def main(argv: list[str] | None = None) -> int:
    """Run the interactive pygame SLAM viewer application.

    Args:
        argv (list[str] | None): Optional CLI argument list.

    Returns:
        int: Process exit code (``0`` on normal quit).
    """
    parser = argparse.ArgumentParser(description="Pygame SLAM Understanding")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="print click coordinates to console",
    )
    args = parser.parse_args(argv)

    if sys.platform.startswith("linux") and "WSL_DISTRO_NAME" in os.environ:
        os.environ.setdefault("SDL_VIDEO_X11_NET_WM_BYPASS_COMPOSITOR", "0")

    pygame.init()

    world_width = 120
    world_height = 80
    cell_size = 8

    show_world_map = DEFAULT_SHOW_WORLD_MAP
    window_size, map_offset_x = compute_view_layout(
        show_world_map=show_world_map,
        world_width=world_width,
        world_height=world_height,
        cell_size=cell_size,
    )
    window = pygame.display.set_mode(window_size)
    pygame.display.set_caption("Pygame SLAM Understanding")

    button_font = pygame.font.Font(None, 24)
    controls = create_ui_controls_for_window(
        window_width=window_size[0], window_height=window_size[1]
    )
    sound_controller = load_sound_controller(
        scan_path=Path("assets/sounds/scan_loop.wav"),
        collision_path=Path("assets/sounds/collision_beep.wav"),
    )

    maze_image = Path("assets/maze.png")
    if maze_image.exists():
        world = build_world_from_image(
            image_path=str(maze_image), width=world_width, height=world_height
        )
    else:
        world = build_demo_world(width=world_width, height=world_height)

    slam_map = reset_slam_map(width=world_width, height=world_height)
    lidar = SimulatedLidar(max_range=30.0, beam_count=72, step_size=1.0)
    pose = RobotPose(x=10.0, y=10.0, theta=0.0)

    clock = pygame.time.Clock()
    running = True
    dragging_left_mouse = False
    accumulate_hits = False
    map_hit_history: set[tuple[int, int]] = set()

    while running:
        moved_this_frame = False
        collision_this_frame = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if should_reset_from_event(event=event, reset_button_rect=controls.reset):
                slam_map = reset_slam_map(width=world_width, height=world_height)
                map_hit_history = set()
                dragging_left_mouse = False
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                show_world_map = not show_world_map
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_g:
                accumulate_hits = not accumulate_hits
                continue
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if controls.toggle_world.collidepoint(event.pos):
                    show_world_map = not show_world_map
                    dragging_left_mouse = False
                    continue
                if controls.accumulate.collidepoint(event.pos):
                    accumulate_hits = not accumulate_hits
                    dragging_left_mouse = False
                    continue

                drag_panel_width = 0
                dragging_left_mouse = True
                old_pose = pose
                pose = apply_mouse_drag_to_pose(
                    pose=pose,
                    mouse_pos=event.pos,
                    panel_width=drag_panel_width,
                    cell_size=cell_size,
                    world=world,
                )
                target_x, target_y = mouse_pos_to_grid(
                    mouse_pos=event.pos,
                    panel_width=drag_panel_width,
                    cell_size=cell_size,
                )
                if pose != old_pose:
                    moved_this_frame = True
                elif (target_x, target_y) != (int(old_pose.x), int(old_pose.y)):
                    collision_this_frame = True
                if args.debug:
                    print(
                        format_click_debug_output(
                            mouse_pos=event.pos,
                            panel_width=drag_panel_width,
                            cell_size=cell_size,
                        )
                    )
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging_left_mouse = False
            if event.type == pygame.MOUSEMOTION and dragging_left_mouse:
                drag_panel_width = 0
                old_pose = pose
                pose = apply_mouse_drag_to_pose(
                    pose=pose,
                    mouse_pos=event.pos,
                    panel_width=drag_panel_width,
                    cell_size=cell_size,
                    world=world,
                )
                target_x, target_y = mouse_pos_to_grid(
                    mouse_pos=event.pos,
                    panel_width=drag_panel_width,
                    cell_size=cell_size,
                )
                if pose != old_pose:
                    moved_this_frame = True
                elif (target_x, target_y) != (int(old_pose.x), int(old_pose.y)):
                    collision_this_frame = True
                if args.debug:
                    print(
                        format_click_debug_output(
                            mouse_pos=event.pos,
                            panel_width=drag_panel_width,
                            cell_size=cell_size,
                        )
                    )

        keys = pygame.key.get_pressed()
        if not dragging_left_mouse:
            updated_pose = handle_motion(keys=keys, pose=pose, speed=0.5)
            if updated_pose != pose and world.is_obstacle(int(updated_pose.x), int(updated_pose.y)):
                collision_this_frame = True
            elif not world.is_obstacle(int(updated_pose.x), int(updated_pose.y)):
                if updated_pose != pose:
                    moved_this_frame = True
                pose = updated_pose

        scan = lidar.scan(world=world, pose=pose)
        slam_map.integrate_scan(pose=pose, scan=scan)

        window.fill(PALETTE["background"])
        if show_world_map:
            draw_world(surface=window, world=world, offset_x=0, cell_size=cell_size)
        else:
            draw_map(surface=window, grid=slam_map, offset_x=map_offset_x, cell_size=cell_size)

        world_scan_pixels = scan_samples_to_pixels(
            pose=pose, scan=scan, cell_size=cell_size, offset_x=0
        )
        map_scan_pixels = scan_samples_to_pixels(
            pose=pose, scan=scan, cell_size=cell_size, offset_x=map_offset_x
        )

        map_current_hits = {end for _, end, hit in map_scan_pixels if hit}
        map_hit_history = update_hit_point_history(
            history=map_hit_history, current_hits=map_current_hits, accumulate=accumulate_hits
        )

        if show_world_map:
            # World ON: world pixels are background, green/red overlays remain visible on top.
            for start, end, _ in world_scan_pixels:
                pygame.draw.line(window, PALETTE["laser"], start, end, 1)
            for hit_point in map_hit_history:
                pygame.draw.circle(window, PALETTE["hit"], hit_point, 2)
        else:
            for start, end, _ in map_scan_pixels:
                pygame.draw.line(window, PALETTE["laser"], start, end, 1)
            for hit_point in map_hit_history:
                pygame.draw.circle(window, PALETTE["hit"], hit_point, 2)

        robot_left = pygame.Rect(
            int(pose.x * cell_size) - 3,
            int(pose.y * cell_size) - 3,
            6,
            6,
        )
        robot_right = pygame.Rect(
            map_offset_x + int(pose.x * cell_size) - 3,
            int(pose.y * cell_size) - 3,
            6,
            6,
        )
        _ = robot_left
        pygame.draw.rect(window, PALETTE["robot"], robot_right)

        draw_button(
            surface=window,
            button_rect=controls.reset,
            font=button_font,
            label_text="RESET (I)",
            bg_color=PALETTE["button_bg"],
            text_color=PALETTE["button_text"],
        )
        draw_button(
            surface=window,
            button_rect=controls.toggle_world,
            font=button_font,
            label_text=f"WORLD {'ON' if show_world_map else 'OFF'} (M)",
            bg_color=PALETTE["button_bg"],
            text_color=PALETTE["button_text"],
        )
        draw_button(
            surface=window,
            button_rect=controls.accumulate,
            font=button_font,
            label_text=f"GREEN {'ACC' if accumulate_hits else 'LIVE'} (G)",
            bg_color=PALETTE["button_bg"],
            text_color=PALETTE["button_text"],
        )

        sound_controller.update_scan(active=moved_this_frame)
        if collision_this_frame:
            sound_controller.play_collision()

        pygame.display.flip()
        clock.tick(60)

    sound_controller.shutdown()
    pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
