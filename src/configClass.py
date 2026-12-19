from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

MIN_WIDTH_HEIGHT = 1
MAX_WIDTH_HEIGHT = 32
MIN_LEVEL_TIME = 3
MAX_LEVEL_TIME = 3600
MAX_LIVES = 99
MAX_POINTS = 1_000_000
MAX_PACGUM = MAX_WIDTH_HEIGHT * MAX_WIDTH_HEIGHT
MAX_LEVELS = 100
MAX_FILENAME_LENGTH = 255
DEFAULT_LEVEL_COUNT = 10
DEFAULT_SEED = 42


def _is_int(v: Any) -> bool:
    """
    True for real integers only (bool is a subclass of int, so exclude it).
    """
    return isinstance(v, int) and not isinstance(v, bool)


def _warn(name: str, v: Any, default: Any) -> None:
    """
    helper function to print a warning message when a configuration value
    is invalid.
    and replaced by default.
    """
    print(f"Warning: Invalid value for {name} ({v!r}). "
          f"Reset to default: {default!r}.")


class Level(BaseModel):
    """
    Represents a single level in the game configuration.
    """
    model_config = ConfigDict(extra="ignore")
    width: int = Field(default=28, ge=MIN_WIDTH_HEIGHT, le=MAX_WIDTH_HEIGHT)
    height: int = Field(default=31, ge=MIN_WIDTH_HEIGHT, le=MAX_WIDTH_HEIGHT)

    @field_validator("width", "height", mode="before")
    @classmethod
    def validate_size(cls, v: Any, info: Any) -> int:
        default_val: int = cls.model_fields[info.field_name].default
        if (not _is_int(v)
                or v < MIN_WIDTH_HEIGHT
                or v > MAX_WIDTH_HEIGHT):
            _warn(info.field_name, v, default_val)
            return default_val
        return int(v)


def default_levels() -> list[Level]:
    return [Level() for _ in range(DEFAULT_LEVEL_COUNT)]


# (min, max) allowed for each integer key of Config
INT_BOUNDS: dict[str, tuple[int, int]] = {
    "lives": (1, MAX_LIVES),
    "level_max_time": (MIN_LEVEL_TIME, MAX_LEVEL_TIME),
    "pacgum": (0, MAX_PACGUM),
    "points_per_pacgum": (0, MAX_POINTS),
    "points_per_super_pacgum": (0, MAX_POINTS),
    "points_per_ghost": (0, MAX_POINTS),
}


class Config(BaseModel):
    model_config = ConfigDict(extra="ignore")
    highscore_filename: str = Field(default="highscores.json", min_length=1,
                                    max_length=MAX_FILENAME_LENGTH)
    levels: list[Level] = Field(default_factory=default_levels,
                                min_length=10, max_length=MAX_LEVELS)
    lives: int = Field(default=3, ge=1, le=MAX_LIVES)
    pacgum: int = Field(default=42, ge=0, le=MAX_PACGUM)
    points_per_pacgum: int = Field(default=10, ge=0, le=MAX_POINTS)
    points_per_super_pacgum: int = Field(default=50, ge=0, le=MAX_POINTS)
    points_per_ghost: int = Field(default=200, ge=0, le=MAX_POINTS)
    seed: int = Field(default=DEFAULT_SEED)
    level_max_time: int = Field(default=90, ge=MIN_LEVEL_TIME,
                                le=MAX_LEVEL_TIME)

    @field_validator(*INT_BOUNDS, mode="before")
    @classmethod
    def validate_int_in_range(cls, v: Any, info: Any) -> int:
        """Integer (not bool) within the bounds listed in INT_BOUNDS."""
        name = info.field_name
        lo, hi = INT_BOUNDS[name]
        default_val: int = cls.model_fields[name].default
        if not _is_int(v) or v < lo or v > hi:
            _warn(name, v, default_val)
            return default_val
        return int(v)

    @field_validator("seed", mode="before")
    @classmethod
    def validate_seed(cls, v: Any) -> int:
        default_val: int = cls.model_fields["seed"].default
        if not _is_int(v):
            _warn("seed", v, default_val)
            return default_val
        return int(v)

    @field_validator("highscore_filename", mode="before")
    @classmethod
    def validate_highscore_filename(cls, v: Any) -> str:
        """Non-empty string, bounded length, no path separators or '..'."""
        default_val: str = cls.model_fields["highscore_filename"].default
        if not isinstance(v, str):
            _warn("highscore_filename", v, default_val)
            return default_val
        name = v.strip()
        if (not name
                or len(name) > MAX_FILENAME_LENGTH
                or name in (".", "..")
                or any(c in name for c in ("/", "\\", "\0"))):
            _warn("highscore_filename", v, default_val)
            return default_val
        return name

    @field_validator("levels", mode="before")
    @classmethod
    def validate_levels(cls, v: Any) -> Any:
        """Falls back to default levels if the list is missing, empty, too
        long or not a list. Non-object entries become default levels."""
        if not isinstance(v, list) or len(v) < 10 or len(v) > MAX_LEVELS:
            _warn("levels", v, f"{DEFAULT_LEVEL_COUNT} default levels")
            return default_levels()
        cleaned = []
        for i, item in enumerate(v):
            if isinstance(item, (dict, Level)):
                cleaned.append(item)
            else:
                _warn(f"levels[{i}]", item, "default level")
                cleaned.append({})
        return cleaned
