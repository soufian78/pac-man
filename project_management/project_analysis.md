# Project Analysis

## Scope

Playable Pac-Man in Python: configuration from a JSON file with `#` comments, mazes from the assigned A-Maze-ing package, persistent top-10 highscores, main menu, pause, win and game-over screens, cheat mode, and a build published on a public platform.

## Technical choices

| Topic | Choice | Reason |
|---|---|---|
| Graphics | pygame | Simple 2D library; the functions used have roughly MLX equivalents |
| Configuration | Pydantic models, per-key fallback to defaults | Subject V.3: invalid values are clamped to defaults with a message, no traceback |
| Game structure | One loop and a state value (menu, playing, paused, won, game over) | One clock, one quit handler, easy to extend |
| Mazes | Wrapper around the assigned package; fixed seed for level 1, random after | Subject VI.1; the package is used as-is |
| Ghost AI | BFS shortest path to chase, farthest cell by path to flee | Works on any generated maze |
| Highscores | Flat JSON `{name: score}` validated by Pydantic; a corrupt file is never overwritten | Simple, readable, unique names by construction |
| Quality | flake8, mypy, unit tests for the config | Subject III |
| Delivery | PyInstaller folder build, private itch.io page, launcher script | Free, unlisted, quick to set up |
