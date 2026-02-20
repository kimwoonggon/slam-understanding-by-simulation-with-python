# Test Failure Report - 2026-02-20 (RED Phase, Dynamic World Layout)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_app_layout.py`

## Root Cause
`tests/test_app_layout.py` imports `compute_view_layout` from `slam_understanding.app`, but the function does not exist yet.

## Resolution Steps
1. Add `compute_view_layout(show_world_map, world_width, world_height, cell_size)`.
2. Update app runtime to resize window and map offset when world mode toggles.
3. Keep controls aligned to the active window width.
4. Re-run tests and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'compute_view_layout'`
