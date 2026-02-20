# SLAM Understanding By Simulation with Python

A cross-platform `pygame` + SLAM learning project for Linux and Windows.

## Demo
[![SLAM Playing Preview](assets/preview.gif)](assets/slam-playing.mp4)

## Features
- Uses `assets/maze.png` as the world map when present
- 2D grid world simulation with obstacles
- Simulated lidar scans
- Red laser rays and green hit points on a black background
- Occupancy-grid SLAM updates
- Side-by-side rendering:
  - left: ground-truth world
  - right: reconstructed SLAM map

## Requirements
- Python 3.11+
- `pygame`
- `numpy`

## Install
Using `uv` (recommended):
```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -e .[dev]
```

Using `pip`:
```bash
python -m pip install -e .
python -m pip install -e .[dev]
```

## Run
With `uv`:
```bash
uv run --python .venv/bin/python python -m slam_understanding.app
```

Debug mode (prints mouse click pixel/grid coordinates):
```bash
uv run --python .venv/bin/python python -m slam_understanding.app --debug
```

With standard Python:
```bash
python -m slam_understanding.app
```

Or via script entrypoint:
```bash
slam-understanding
```

## Validate
```bash
uv run --python .venv/bin/python python .agents/skills/lint-and-validate/scripts/lint_runner.py .
```

## Controls
- Move robot: `W A S D` or arrow keys
- Mouse drag: hold left button and move to reposition robot continuously (cannot pass through wall cells)
- Reset reconstructed map: click `RESET (I)` button or press `I`
- Toggle full-map panel visibility: `WORLD ON/OFF (M)` button or `M` (starts OFF by default, no empty space when OFF)
- Toggle green hit behavior: `GREEN LIVE/ACC (G)` button or `G`
- Quit: window close button

## WSL Notes
If you run from WSL, make sure GUI forwarding is enabled (WSLg on Windows 11 works out of the box).
