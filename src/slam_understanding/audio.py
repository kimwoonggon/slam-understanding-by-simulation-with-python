from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Protocol

import pygame


class _SoundLike(Protocol):
    def play(self, loops: int = 0, /) -> object:
        ...

    def stop(self) -> None:
        ...


@dataclass
class SoundController:
    """Runtime sound playback controller.

    Attributes:
        scan_sound (_SoundLike | None): Loopable sound for movement/scanning.
        collision_sound (_SoundLike | None): One-shot sound for collision warning.
        enabled (bool): Whether audio playback is active.
        time_fn (Callable[[], float]): Time source used for cooldown handling.
        collision_cooldown (float): Minimum seconds between collision sounds.
    """

    scan_sound: _SoundLike | None
    collision_sound: _SoundLike | None
    enabled: bool
    time_fn: Callable[[], float] = time.monotonic
    collision_cooldown: float = 0.2

    def __post_init__(self) -> None:
        """Initialize internal runtime state.

        Args:
            None

        Returns:
            None: Sets scan/collision playback state.
        """
        self._scan_playing = False
        self._last_collision_time = -10_000.0

    def update_scan(self, active: bool) -> None:
        """Start/stop the scan loop depending on movement state.

        Args:
            active (bool): Whether scan/movement sound should be playing.

        Returns:
            None: Updates playback state.
        """
        if not self.enabled or self.scan_sound is None:
            return
        if active and not self._scan_playing:
            self.scan_sound.play(-1)
            self._scan_playing = True
        if not active and self._scan_playing:
            self.scan_sound.stop()
            self._scan_playing = False

    def play_collision(self) -> None:
        """Play collision warning sound with cooldown.

        Args:
            None

        Returns:
            None: Plays sound if cooldown elapsed.
        """
        if not self.enabled or self.collision_sound is None:
            return

        now = self.time_fn()
        if now - self._last_collision_time < self.collision_cooldown:
            return
        self.collision_sound.play()
        self._last_collision_time = now

    def shutdown(self) -> None:
        """Stop all controller-managed sounds.

        Args:
            None

        Returns:
            None: Stops ongoing scan playback.
        """
        if self.scan_sound is not None:
            self.scan_sound.stop()
        self._scan_playing = False



def load_sound_controller(scan_path: Path, collision_path: Path) -> SoundController:
    """Load project sounds and create a safe runtime controller.

    Args:
        scan_path (Path): Path to loopable movement/scan sound.
        collision_path (Path): Path to collision alert sound.

    Returns:
        SoundController: Enabled controller when assets/audio are available,
            otherwise a disabled no-op controller.
    """
    try:
        pygame.mixer.init()
        scan_sound = pygame.mixer.Sound(str(scan_path))
        collision_sound = pygame.mixer.Sound(str(collision_path))
        return SoundController(
            scan_sound=scan_sound,
            collision_sound=collision_sound,
            enabled=True,
        )
    except (pygame.error, FileNotFoundError):
        return SoundController(scan_sound=None, collision_sound=None, enabled=False)
