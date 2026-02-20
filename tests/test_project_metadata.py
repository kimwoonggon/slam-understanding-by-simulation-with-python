from __future__ import annotations

import tomllib
from pathlib import Path


def test_project_name_matches_repository_branding() -> None:
    pyproject = Path('pyproject.toml')
    data = tomllib.loads(pyproject.read_text(encoding='utf-8'))

    assert data['project']['name'] == 'slam-understanding-by-simulation-with-python'
