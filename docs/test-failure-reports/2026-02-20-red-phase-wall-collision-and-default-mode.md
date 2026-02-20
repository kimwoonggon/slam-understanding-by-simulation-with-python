# Test Failure Report - 2026-02-20 (RED Phase, Wall Collision and Default Mode)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_app_wall_collision_and_defaults.py`

## Root Cause
`tests/test_app_wall_collision_and_defaults.py` imports `DEFAULT_SHOW_WORLD_MAP` from `slam_understanding.app`, but it does not exist yet.

## Resolution Steps
1. Add `DEFAULT_SHOW_WORLD_MAP = False` and initialize world visibility from it.
2. Update mouse-drag movement to use path collision checks so movement cannot pass through walls.
3. Re-run tests and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'DEFAULT_SHOW_WORLD_MAP'`
