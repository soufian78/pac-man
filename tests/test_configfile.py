from src.config_loader import ConfigLoader

configs = ConfigLoader("config.json").get_config()
print(configs.model_dump_json(indent=4))

import json
import pytest
from pathlib import Path

# Assuming your load_config function is imported from your modules
# from src.config import load_config

def load_config(file_path : str) -> dict:
    configs = ConfigLoader(file_path).get_config()
    return configs.model_dump()

def test_load_config_valid_and_ignores_comments(tmp_path):
    """Test that valid JSON with comments is parsed correctly and comments are stripped."""
    config_data = """
    # Game Configuration File
    {
        "lives": 5, 
        "seed": 42,
        "points_per_pacgum": 15
    }
    # End of file comment
    """
    config_file = tmp_path / "config.json"
    config_file.write_text(config_data)

    config = load_config(str(config_file))

    assert config["lives"] == 5
    assert config["seed"] == 42
    assert config["points_per_pacgum"] == 15

def test_load_config_missing_file_falls_back_to_defaults(tmp_path):
    """Test that a missing config file gracefully falls back to defaults without crashing."""
    non_existent_file = tmp_path / "missing.json"

    config = load_config(str(non_existent_file))

    # Verify safe defaults are applied
    assert config["lives"] == 3
    assert config["seed"] == 42
    assert config["highscore_filename"] == "highscores.json"

def test_load_config_malformed_json_handles_gracefully(tmp_path):
    """Test that invalid JSON syntax triggers fallback defaults rather than a traceback."""
    malformed_data = """
    {
        "lives": 3,
        "seed": 42  # Missing closing brace or trailing comma error
    """
    config_file = tmp_path / "config.json"
    config_file.write_text(malformed_data)

    config = load_config(str(config_file))

    # Should fall back to defaults safely
    assert config["lives"] == 3
    assert config["seed"] == 42

def test_load_config_ignores_unknown_keys(tmp_path):
    """Test that unknown configuration keys are ignored cleanly."""
    config_data = """
    {
        "lives": 3,
        "completely_unknown_setting": "should_not_crash"
    }
    """
    config_file = tmp_path / "config.json"
    config_file.write_text(config_data)

    config = load_config(str(config_file))

    assert config["lives"] == 3
    assert "completely_unknown_setting" not in config or config.get("completely_unknown_setting") is None



DEFAULTS = {
    "highscore_filename": "highscores.json",
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
}
DEFAULT_WIDTH = 28
DEFAULT_HEIGHT = 31
DEFAULT_LEVEL_COUNT = 10


def _load(tmp_path, data):
    """Write `data` as JSON in tmp_path and load it with load_config."""
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(data))
    return load_config(str(config_file))


def _lvl(level, key):
    """Read a level value whether levels are dicts or model objects."""
    return level[key] if isinstance(level, dict) else getattr(level, key)


# ---------- unknown / missing keys ----------

def test_load_config_ignores_unknown_keys(tmp_path):
    """Test that unknown configuration keys are ignored cleanly."""
    config_data = """
    {
        "lives": 3,
        "completely_unknown_setting": "should_not_crash"
    }
    """
    config_file = tmp_path / "config.json"
    config_file.write_text(config_data)

    config = load_config(str(config_file))

    assert config["lives"] == 3
    assert "completely_unknown_setting" not in config or \
        config.get("completely_unknown_setting") is None


def test_load_config_empty_object_uses_defaults(tmp_path, capsys):
    """Test that an empty config falls back to every default silently."""
    config = _load(tmp_path, {})

    for key, value in DEFAULTS.items():
        assert config[key] == value
    assert len(config["levels"]) == DEFAULT_LEVEL_COUNT
    assert capsys.readouterr().out == ""


def test_too_many_levels_are_overwritten(tmp_path, capsys):
    """Test that valid values are loaded unchanged."""
    data = {
        "highscore_filename": "scores.json",
        "lives": 5,
        "pacgum": 10,
        "points_per_pacgum": 1,
        "points_per_super_pacgum": 2,
        "points_per_ghost": 3,
        "seed": 7,
        "level_max_time": 30,
        "levels": [{"width": 10, "height": 12}],
    }
    config = _load(tmp_path, data)

    for key, value in data.items():
        if key != "levels":
            assert config[key] == value
    assert len(config["levels"]) == 10
    assert _lvl(config["levels"][0], "width") == 28
    assert _lvl(config["levels"][0], "height") == 31
    assert "Warning" in capsys.readouterr().out


# ---------- lives (>= 1) ----------

@pytest.mark.parametrize("value", [0, -1, -100, 3.5, "three", None])
def test_load_config_invalid_lives_uses_default(tmp_path, capsys, value):
    """Test that invalid lives is reset to the default with a warning."""
    config = _load(tmp_path, {"lives": value})

    assert config["lives"] == DEFAULTS["lives"]
    assert "Warning" in capsys.readouterr().out


def test_load_config_lives_minimum_is_accepted(tmp_path):
    """Test that the lowest valid value (1) is kept."""
    assert _load(tmp_path, {"lives": 1})["lives"] == 1


# ---------- level_max_time (>= 3) ----------

@pytest.mark.parametrize("value", [2, 0, -10, 1.5, "90", None])
def test_load_config_invalid_level_max_time(tmp_path, capsys, value):
    """Test that a too small or non-integer level_max_time is reset."""
    config = _load(tmp_path, {"level_max_time": value})

    assert config["level_max_time"] == DEFAULTS["level_max_time"]
    assert "Warning" in capsys.readouterr().out


def test_load_config_level_max_time_minimum_is_accepted(tmp_path):
    """Test that the lowest valid value (3) is kept."""
    assert _load(tmp_path, {"level_max_time": 3})["level_max_time"] == 3


# ---------- non-negative integer keys (>= 0) ----------

@pytest.mark.parametrize("key", [
    "pacgum",
    "points_per_pacgum",
    "points_per_super_pacgum",
    "points_per_ghost",
])
@pytest.mark.parametrize("value", [-1, -50, 2.5, "10", None])
def test_load_config_invalid_non_negative_keys(tmp_path, capsys, key, value):
    """Test that negative or non-integer values are reset to the default."""
    config = _load(tmp_path, {key: value})

    assert config[key] == DEFAULTS[key]
    assert "Warning" in capsys.readouterr().out


@pytest.mark.parametrize("key", [
    "pacgum",
    "points_per_pacgum",
    "points_per_super_pacgum",
    "points_per_ghost",
])
def test_load_config_zero_is_valid_for_non_negative_keys(tmp_path, key):
    """Test that 0 is accepted for keys that only require >= 0."""
    assert _load(tmp_path, {key: 0})[key] == 0


# ---------- seed ----------

@pytest.mark.parametrize("value", [1.5, "42", None, [], {}])
def test_load_config_invalid_seed(tmp_path, capsys, value):
    """Test that a non-integer seed is reset to 42."""
    config = _load(tmp_path, {"seed": value})

    assert config["seed"] == DEFAULTS["seed"]
    assert "Warning" in capsys.readouterr().out


@pytest.mark.parametrize("value", [0, -5, 123456])
def test_load_config_valid_seed(tmp_path, value):
    """Test that any integer seed (including negative) is kept."""
    assert _load(tmp_path, {"seed": value})["seed"] == value


# ---------- highscore_filename ----------

@pytest.mark.parametrize("value", ["", "   ", 123, None, [], {}])
def test_load_config_invalid_highscore_filename(tmp_path, capsys, value):
    """Test that an empty or non-string filename is reset to default."""
    config = _load(tmp_path, {"highscore_filename": value})

    assert config["highscore_filename"] == DEFAULTS["highscore_filename"]
    assert "Warning" in capsys.readouterr().out


def test_load_config_highscore_filename_is_stripped(tmp_path):
    """Test that surrounding whitespace is removed from the filename."""
    config = _load(tmp_path, {"highscore_filename": "  scores.json  "})

    assert config["highscore_filename"] == "scores.json"


# ---------- levels ----------

@pytest.mark.parametrize("value", [[], None, "levels", 5, {}])
def test_load_config_invalid_levels_use_default_levels(
        tmp_path, capsys, value):
    """Test that missing, empty or non-list levels fall back to defaults."""
    config = _load(tmp_path, {"levels": value})

    assert len(config["levels"]) == DEFAULT_LEVEL_COUNT
    assert _lvl(config["levels"][0], "width") == DEFAULT_WIDTH
    assert _lvl(config["levels"][0], "height") == DEFAULT_HEIGHT
    assert "Warning" in capsys.readouterr().out


def test_load_config_level_missing_keys_use_defaults(tmp_path):
    """Test that a level without width/height gets the default size."""
    config = _load(tmp_path, {"levels": [{}]})

    assert _lvl(config["levels"][0], "width") == DEFAULT_WIDTH
    assert _lvl(config["levels"][0], "height") == DEFAULT_HEIGHT


@pytest.mark.parametrize("key,default", [
    ("width", DEFAULT_WIDTH),
    ("height", DEFAULT_HEIGHT),
])
@pytest.mark.parametrize("value", [0, -1, 10**9, 2.5, "10", None])
def test_load_config_invalid_level_size_uses_default(
        tmp_path, capsys, key, default, value):
    """Test that width/height below min, above max or non-int are reset."""
    config = _load(tmp_path, {"levels": [{key: value}]})

    assert _lvl(config["levels"][0], key) == default
    assert "Warning" in capsys.readouterr().out


def test_load_config_level_size_minimum_is_accepted(tmp_path):
    """Test that the smallest valid size (1x1) is kept."""
    config = _load(tmp_path, {"levels": [{"width": 1, "height": 1}] * 10})

    assert _lvl(config["levels"][0], "width") == 1
    assert _lvl(config["levels"][0], "height") == 1


def test_load_config_level_ignores_unknown_keys(tmp_path):
    """Test that unknown keys inside a level are ignored."""
    config = _load(tmp_path, {"levels": [{"width": 10, "color": "red"}] * 10})

    assert _lvl(config["levels"][0], "width") == 10


def test_load_config_mixed_valid_and_invalid_levels(tmp_path):
    """Test that an invalid level does not affect valid ones."""
    config = _load(tmp_path, {"levels": [
        {"width": 0, "height": -3}] + [{"width": 15, "height": 20}] * 9
    })

    sizes = [(_lvl(lv, "width"), _lvl(lv, "height"))
             for lv in config["levels"]]
    assert sizes == [(DEFAULT_WIDTH, DEFAULT_HEIGHT), (15, 20), (15, 20), (15, 20), (15, 20),
                     (15, 20), (15, 20), (15, 20), (15, 20), (15, 20)]


# ---------- everything wrong at once ----------

def test_load_config_all_invalid_does_not_crash(tmp_path, capsys):
    """Test that many invalid keys at once all fall back to defaults."""
    config = _load(tmp_path, {
        "highscore_filename": "",
        "lives": 0,
        "pacgum": -1,
        "points_per_pacgum": "ten",
        "points_per_super_pacgum": None,
        "points_per_ghost": -200,
        "seed": "abc",
        "level_max_time": 1,
        "levels": [],
    })

    for key, value in DEFAULTS.items():
        assert config[key] == value
    assert len(config["levels"]) == DEFAULT_LEVEL_COUNT
    assert capsys.readouterr().out.count("Warning") >= len(DEFAULTS)


# test_load_config_ignores_unknown_keys(tmp_path=Path("."))
# test_load_config_malformed_json_handles_gracefully(tmp_path=Path("."))
# test_load_config_missing_file_falls_back_to_defaults(tmp_path=Path("."))
# test_load_config_valid_and_ignores_comments(tmp_path=Path("."))

if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
