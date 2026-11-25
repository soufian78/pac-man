from src.maze import Maze
from src.configClass import Config
from src.config_loader import ConfigLoader
from src.renderer import Renderer

def main() -> None:
    parser = ConfigLoader("config.json")
    config = parser.get_config()
    # print(config.model_dump_json(indent=4))
    renderer = Renderer(config)



if __name__ == "__main__":
    main()
