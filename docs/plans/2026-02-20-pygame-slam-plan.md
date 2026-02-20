# Code Writing Plan - 2026-02-20

## Objective
Implement a cross-platform (Linux/Windows) `pygame` + SLAM educational project, following TDD.

## Planned Steps
1. Define testable SLAM core interfaces and write failing tests first.
2. Run tests to capture RED-phase failure.
3. Implement minimal production code to satisfy tests.
4. Build a pygame simulation app that uses the tested core.
5. Run full test suite, lint, and type checks.
6. Document usage for WSL/Linux/Windows.

## Plan Change Log
- No changes yet.
- Updated on 2026-02-20: switched environment and package workflow to `uv` in WSL, and added `uv`-based run/validation instructions.
- Updated on 2026-02-20: added mouse-drag control requirement; robot now follows left-button drag and debug mode prints coordinates continuously during drag motion.
- Updated on 2026-02-20: app now loads `assets/maze.png` into the world grid automatically (dark pixels as obstacles), with fallback to the demo map if the file is missing.
- Updated on 2026-02-20: switched renderer to black-background theme and added red laser beam + green hit-point overlays to match reference style preference.
- Updated on 2026-02-20: added `RESET SLAM MAP` button; clicking it reinitializes only the reconstructed occupancy map while keeping the world and robot controls active.
- Updated on 2026-02-20: added keyboard shortcuts and mode buttons: `I` reset, `M` world panel show/hide, `G` green-hit live vs accumulated mode.
- Updated on 2026-02-20: defaulted world visibility to OFF at startup and strengthened mouse-drag collision to stop at the last free cell before wall barriers.
- Updated on 2026-02-20: refactored `app.py` into modular files (`movement.py`, `rendering.py`, `ui_controls.py`, `world_loader.py`) while preserving existing public imports from `app.py`.
- Updated on 2026-02-20: implemented dynamic view layout so world-off mode uses a single map panel (no empty reserved space), and world-on mode expands to two panels at runtime.
