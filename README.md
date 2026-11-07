<<<<<<< HEAD
*This project has been created as part of the 42 curriculum by skabny, selmoulo.*

# A-Maze-ing Pac-Man

## Description

## Instructions
### Dependency Setup & Installation

To set up the required local dependencies before running the build pipeline, create a directory named `mazegenerator` in the root of your project repository:

```bash
mkdir -p mazegenerator
```

Place your compiled wheel file (e.g., `mazegen-0.1.0-py3-none-any.whl`) directly inside the `mazegenerator/` directory. Once the `.whl` package is in place, execute `make` (or `make install`) from your terminal. The `Makefile` will automatically set up the virtual environment, install all third-party packages listed in `requirements.txt`, and perform a local wheel installation of `mazegen` into your environment.

## General Software Architecture

## Configuration
The game reads its parameters from an external JSON configuration file (config.json). The configuration parser is built to be resilient, flexible, and fully compliant with game specifications.


### Validation rules

- **comments** → lines starting with "#" are ignored.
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
| `pacgum` | integer | `42` | `0` to `10000` | Number of pac-gums in the maze |
| `points_per_pacgum` | integer | `10` | `0` to `1000000` | Points for eating a pac-gum |
| `points_per_super_pacgum` | integer | `50` | `0` to `1000000` | Points for eating a super pac-gum |
| `points_per_ghost` | integer | `200` | `0` to `1000000` | Points for eating a ghost |
| `seed` | integer | `42` | Any integer | Seed for the random generator (same seed gives the same maze) |
| `level_max_time` | integer | `90` | `3` to `3600` | Maximum time per level, in seconds |


### Level object

Each entry of `levels` is an object with the following keys (also optional):

| Key | Type | Default | Constraint | Description |
|---|---|---|---|---|
| `width` | integer | `28` | `>= 1 & <=100` | Maze width in cells |
| `height` | integer | `31` | `>= 1 & <=100` | Maze height in cells |

An invalid `width` or `height` falls back to its default for that level only. Unknown keys inside a level are ignored.

If `levels` is missing, is not a list, or is empty, the 10 default levels are used.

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
  "level_max_time": 90,
  "levels": [
    { "width": 28, "height": 31 },
    { "width": 20, "height": 20 }
  ]
}
```

### Example of fallback behavior

```json
{ "lives": 0, "level_max_time": "fast", "levels": [] }
```

Prints a warning for each invalid key and runs with `lives = 3`, `level_max_time = 90` and the 10 default levels.


## Maze Generation Implementation

## Highscore

## Resources
=======
*This project has been created as part of the 42 curriculum by skabny, selmoulo.*

# A-Maze-ing Pac-Man

## Description

## Instructions

## General Software Architecture

## Configuration
The game reads its parameters from an external JSON configuration file (config.json). The configuration parser is built to be resilient, flexible, and fully compliant with game specifications.


### Validation rules

- **comments** → lines starting with "#" are ignored.
- **Missing key** → the default value is used silently.
- **Invalid value** (wrong type, or out of range) → a warning is printed and the key's default value is used. The program does not crash.
- **Unknown keys** are ignored.
- **Integer keys** must be real JSON integers. Floats (`3.5`), strings (`"3"`) and `null` are considered invalid.

### Keys

| Key | Type | Default | Constraint | Description |
|---|---|---|---|---|
| `highscore_filename` | string | `"highscores.json"` | Non-empty after stripping whitespace, at most 255 characters, no `/`, `\` or null character, not `.` or `..` | File where high scores are stored |
| `levels` | list of level objects | 10 levels of 28x31 | 1 to 100 entries; an entry that is not an object is replaced by a default level | Definition of each level, in play order |
| `lives` | integer | `3` | `1` to `99` | Number of lives at the start of the game |
| `pacgum` | integer | `42` | `0` to `10000` | Number of pac-gums in the maze |
| `points_per_pacgum` | integer | `10` | `0` to `1000000` | Points for eating a pac-gum |
| `points_per_super_pacgum` | integer | `50` | `0` to `1000000` | Points for eating a super pac-gum |
| `points_per_ghost` | integer | `200` | `0` to `1000000` | Points for eating a ghost |
| `seed` | integer | `42` | Any integer | Seed for the random generator (same seed gives the same maze) |
| `level_max_time` | integer | `90` | `3` to `3600` | Maximum time per level, in seconds |


### Level object

Each entry of `levels` is an object with the following keys (also optional):

| Key | Type | Default | Constraint | Description |
|---|---|---|---|---|
| `width` | integer | `28` | `>= 1 & <=100` | Maze width in cells |
| `height` | integer | `31` | `>= 1 & <=100` | Maze height in cells |

An invalid `width` or `height` falls back to its default for that level only. Unknown keys inside a level are ignored.

If `levels` is missing, is not a list, or is empty, the 10 default levels are used.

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
  "level_max_time": 90,
  "levels": [
    { "width": 28, "height": 31 },
    { "width": 20, "height": 20 }
  ]
}
```

### Example of fallback behavior

```json
{ "lives": 0, "level_max_time": "fast", "levels": [] }
```

Prints a warning for each invalid key and runs with `lives = 3`, `level_max_time = 90` and the 10 default levels.


## Maze Generation Implementation

## Highscore

## Resources
>>>>>>> origin/main
