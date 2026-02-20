# Test Failure Report - 2026-02-20 (RED Phase, World Mode No Accumulation)

## Command
`uv run --python .venv/bin/python pytest -q tests/test_world_mode_hits.py`

## Root Cause
`tests/test_world_mode_hits.py` imports `update_world_hit_history` from `slam_understanding.app`, but the function does not exist.

## Resolution Steps
1. Add `update_world_hit_history(history, current_hits)` in `app.py`.
2. Ensure world-mode rendering uses only current-frame green hits (no accumulation).
3. Keep map-panel accumulation behavior unchanged.
4. Re-run tests and lint/type checks.

## Test Outcomes
- Status: **Failed as expected**
- Error: `ImportError: cannot import name 'update_world_hit_history'`
