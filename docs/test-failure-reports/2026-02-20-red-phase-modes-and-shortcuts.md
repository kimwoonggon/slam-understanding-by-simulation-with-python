# Test Failure Report - 2026-02-20 (RED Phase, Modes and Shortcuts)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_app_modes.py`

## Root Cause
`tests/test_app_modes.py` imports new mode/shortcut helpers from `slam_understanding.app`, but these helpers do not exist yet.

## Resolution Steps
1. Add helper functions for reset shortcut and mode buttons.
2. Add `I` keyboard shortcut to reset reconstructed SLAM map.
3. Add world-visibility toggle mode/button.
4. Add green-hit accumulation toggle mode/button.
5. Re-run tests and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'create_accumulate_button_rect'`
