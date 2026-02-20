# Test Failure Report - 2026-02-20 (RED Phase, Reset Button)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_app_reset_button.py`

## Root Cause
`tests/test_app_reset_button.py` imports `create_reset_button_rect`, `is_reset_button_click`, and `reset_slam_map` from `slam_understanding.app`, but these functions do not exist yet.

## Resolution Steps
1. Add reset-button helpers in `src/slam_understanding/app.py`.
2. Draw a reset button on the SLAM map panel.
3. On left-click inside the button, replace the reconstructed map with a new empty `OccupancyGridMap`.
4. Re-run tests and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'create_reset_button_rect'`
