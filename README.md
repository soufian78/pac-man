*This project has been created as part of the 42 curriculum by skabny, selmoulo.*

# A-Maze-ing Pac-Man

## Description

A Pac-Man clone written in Python with pygame. Mazes come from the assigned A-Maze-ing package (`mazegenerator`), the game is tuned through a JSON configuration file, and the top 10 scores are saved to disk. It has a main menu, pause, win and game-over screens, a cheat mode for reviewers, and a PyInstaller build published on itch.io.

## General Software Architecture

- `pac-man.py`: entry point. Checks the argument, loads the config, runs `Game`.
- `src/config_loader.py`, `src/configClass.py`: `ConfigLoader` reads the JSON (with `#` comments); the Pydantic models `Config` and `Level` validate it and supply defaults.
- `src/game.py`: `Game` owns the loop, the states (menu, playing, paused, won, game over), level building, scoring and cheats.
- `src/maze.py`: `Maze` wraps `mazegenerator` and provides wall tests.
- `src/ghosts.py`, `src/player.py`, `src/collectibles.py`: `Ghost`, `Player` and `Collectible`.
- `src/renderer.py`, `src/menu.py`: drawing of the game, HUD and end screens, and the main menu.
- `src/highscore.py`: `HighScores` (validated model) and `ScoresParser` (load and save).

`Game` creates and connects all the other objects.

## Project Management

Two-person project (42 curriculum), October to December 2026. Work was split by module between the two members.

### Team

| Member | Responsibilities |
|---|---|
| Soufian | Game engine: class schemas, ghost movements, cheat mode |
| Soundousse | Graphics and parsing: config parsing, level rendering, highscores, menus, packaging |

### Documents

- [tasks_progress.md](tasks_progress.md): task list with owner, date and status
- [project_analysis.md](project_analysis.md): scope and technical choices
- [risk_analysis.md](risk_analysis.md): risks and mitigations
- [acceptance_tests.md](acceptance_tests.md): feature test plan and bugs fixed


## Instructions

Requires Python 3.10+ (developed with 3.13). Put the assigned `.whl` in `mazegenerator-00001/`, then:

```
make install     # .venv, mazegenerator wheel, requirements.txt
make run         # python3 pac-man.py config.json
make lint        # flake8 + mypy (lint-strict: mypy --strict)
make package     # PyInstaller build in dist/pac-man/
make debug       # run under pdb
make clean
```

The game takes exactly one argument: the config file (`python3 pac-man.py config.json`). Controls and rules are shown in the in-game Instructions and in `PLAYER_README.txt`: arrows or WASD to move, `P` to pause, `F1` to toggle cheat mode, then `F2` to `F6` for the cheats.

The packaged build is started with `./pac-man.sh` (or `./pac-man config.json`) and is uploaded to itch.io with `butler push dist/pac-man <user>/<game>:<channel>` to the link https://sndsugf.itch.io/pac-man.

## Configuration
The game reads its parameters from an external JSON configuration file (config.json). The configuration parser is built to be resilient, flexible, and fully compliant with game specifications.


### Validation rules

- **comments** → lines starting with "#" are ignored.
- **Missing file or invalid JSON** → a message is printed and all defaults are used.
- **Missing key** → the default value is used silently.
- **Invalid value** (wrong type, or out of range) → a warning is printed and the key's default value is used. The program does not crash.
- **Unknown keys** are ignored.
- **Integer keys** must be real JSON integers. Floats (`3.5`), strings (`"3"`) and `null` are considered invalid.

### Keys

| Key | Type | Default | Constraint | Description |
|---|---|---|---|---|
| `highscore_filename` | string | `"highscores.json"` | Non-empty after stripping whitespace, at most 255 characters, no `/`, `\` or null character, not `.` or `..` | File where high scores are stored |
| `levels` | list of level objects | 10 levels of 28x31 | 10 to 100 entries; an entry that is not an object is replaced by a default level | Definition of each level, in play order |
| `lives` | integer | `3` | `1` to `99` | Number of lives at the start of the game |
| `pacgum` | integer | `42` | `0` to `1024` | Number of pac-gums per level (at most the free cells of the maze) |
| `points_per_pacgum` | integer | `10` | `0` to `1000000` | Points for eating a pac-gum |
| `points_per_super_pacgum` | integer | `50` | `0` to `1000000` | Points for eating a super pac-gum |
| `points_per_ghost` | integer | `200` | `0` to `1000000` | Points for eating a ghost |
| `seed` | integer | `42` | Any integer | Maze seed for level 1 (later levels use a random seed) |
| `level_max_time` | integer | `90` | `3` to `3600` | Maximum time per level, in seconds |


### Level object

Each entry of `levels` is an object with the following keys (also optional):

| Key | Type | Default | Constraint | Description |
|---|---|---|---|---|
| `width` | integer | `28` | `1` to `32` | Maze width in cells |
| `height` | integer | `31` | `1` to `32` | Maze height in cells |

An invalid `width` or `height` falls back to its default for that level only. Unknown keys inside a level are ignored.

If `levels` is missing, is not a list, or has fewer than 10 or more than 100 entries, the 10 default levels are used.

### Example

```json
{
  "highscore_filename": "highscores.json",
  "lives": 3,
  "pacgum": 42,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "seed": 42,
  "level_max_time": 90
}
```

`levels` is left out here, so the 10 default levels are used. A custom list needs at least 10 `{ "width": ..., "height": ... }` entries.

### Example of fallback behavior

```json
{ "lives": 0, "level_max_time": "fast", "levels": [] }
```

Prints a warning for each invalid key and runs with `lives = 3`, `level_max_time = 90` and the 10 default levels.


## Maze Generation

`Maze` (`src/maze.py`) calls `MazeGenerator((width, height), seed=seed)` from the assigned package and keeps its `.maze` grid: one integer per cell whose bits 1, 2, 4 and 8 mean a closed North, East, South or West wall (15 is a fully closed block). Level 1 uses the `seed` from the config; the next levels use a random seed.

## Implementation

- The loop runs at 60 FPS. `Game.state` decides what is updated and drawn; movement and ghosts use per-entity delays based on `pygame.time.get_ticks()`.
- Ghosts follow BFS shortest paths: they chase the player, and when edible they step to the neighbor farthest from the player by path. An eaten ghost respawns in its corner after 5 s. Power mode lasts 8 s, and ghosts get 10% faster each level (never below 80 ms).
- The level timer starts at the first move and pauses when the game is paused; running out of time ends the game. Score and lives carry over between levels.
- Cheat mode (`F1`, then `F2` to `F6`): invincibility, level skip, ghost freeze (`F4` or `F`), +1 life, fast player.

## Highscore

The top 10 are stored in `highscore_filename` (default `highscores.json`) as a flat JSON object `{"NAME": score}`. This is human-readable, and a name can only appear once because it is the key. `HighScores` (Pydantic) enforces names of at most 10 letters, digits or spaces, integer scores from 0 to 100,000,000, at most 10 entries, sorted from highest to lowest. `ScoresParser.add_score` is used on the win and game-over screens: an existing name is only updated with a strictly higher score, and when the table is full a new score must beat the lowest one. A missing file means no scores yet. A corrupt file prints a warning once and is never overwritten: new scores are rejected until it is fixed. The menu shows the current top 10.

## Resources

- [pygame documentation](https://www.pygame.org/docs/): display, events, drawing, fonts and time
- [PyInstaller manual](https://pyinstaller.org/en/stable/): spec files and one-folder builds
- [Pydantic documentation](https://docs.pydantic.dev/): models and field validators used for the config and the highscores
- [Python `json` module](https://docs.python.org/3/library/json.html)
- [itch.io butler](https://itch.io/docs/butler/): uploading builds with `butler push`
- [itch.io access control](https://itch.io/docs/creators/access-control): draft and restricted pages

- [flake8](https://flake8.pycqa.org/) and [mypy](https://mypy.readthedocs.io/)


### Use of AI

AI (Claude) was used as an assistant for review, debugging and documentation.

- **Architecture advice:** how to organize the menu, game and end screens as states of a single game loop.
- **Lint and typing:** fixing flake8 and mypy findings (formatting, imports, type hints) without changing behavior; the old and new code were compared.
- **Packaging:** the PyInstaller spec, the Makefile `package` rule, the launcher script and the itch.io upload steps.
- **Documentation:** drafts of the README sections, the player instructions, the project-management files and this resources list.
- **Git:** gives useful commands for specific scenarios.

