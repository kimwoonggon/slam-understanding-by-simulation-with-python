# Test Failure Report - 2026-02-20 (RED Phase, Mouse Drag Move)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_app_mouse_drag.py`

## Root Cause
`tests/test_app_mouse_drag.py` imports `apply_mouse_drag_to_pose` from `slam_understanding.app`, but the function does not exist yet.

## Resolution Steps
1. Add `apply_mouse_drag_to_pose` to convert mouse position to world-grid coordinates.
2. Update main loop to support left-button drag movement.
3. In debug mode, print coordinates continuously during drag motion.
4. Re-run targeted tests, full tests, and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'apply_mouse_drag_to_pose'`
