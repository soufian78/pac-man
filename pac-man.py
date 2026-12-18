"""Launch the Pac-Man game: python3 pac-man.py config.json."""

import sys

from src.config_loader import ConfigLoader
from src.game import Game


def main() -> int:
    """Parse the command line, load the config and run the game."""
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".json"):
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 1
    config = ConfigLoader(sys.argv[1]).get_config()
    game = Game(config)
    game.run()
    print(config.levels[0].height)
    return 0


if __name__ == "__main__":
    sys.exit(main())
