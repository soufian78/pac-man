<<<<<<< HEAD
import json
from pathlib import Path
from .configClass import Config


class ConfigLoader:
    """
    Read a JSON configuration file and build a Config from it.

    The file is JSON with one extension: comments starting with '#' are
    ignored. Missing or invalid values fall back to their defaults (a
    warning is printed for invalid ones) and unknown keys are ignored.
    If the file does not exist or an error occurs during parsing, a Config
    object with default values is returned.

    Args:
        file_path (str): Path to the configuration file to parse.

    Methods:
        get_config() -> Config: Parse the file and return a validated
            Config object.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path

    def _check_file(self) -> bool:
        """
        Check if the configuration file exists and is accessible.
        Returns:
            bool: True if the file exists and is accessible, False otherwise.
        """
        try:
            with open(self.file_path, 'r'):
                return True
        except FileNotFoundError:
            print("Error: The requested file does not exist.")
            return False
        except PermissionError:
            print("Error: You do not have the permissions to access the file.")
            return False
        except OSError as e:
            print(f"I/O error occurred: {e.strerror}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return False

    def _parse(self) -> dict:
        """
        Parse the configuration file, ignoring comments and returning a
        dictionary of all keys found in the config file.
        Returns:
            dict: The parsed configuration as a dictionary, if parsing is
                successful. If the file does not exist or an error occurs
                during parsing,
                an empty dictionary is returned.
        """
        if not self._check_file():
            print("Using default configuration.")
            return dict()

        lines = Path(self.file_path).read_text(encoding="utf-8").splitlines()
        cleaned_lines = [
            line for line in lines
            if not line.strip().startswith("#")
        ]
        cleaned_content = "\n".join(cleaned_lines)

        try:
            user_config: dict = json.loads(cleaned_content)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print("Using default configuration.")
            return dict()

        return user_config

    def get_config(self) -> Config:
        """
        Get the configuration as a Config object.
        Returns:
            Config: The configuration object, populated with values from
                the parsed configuration file or defaults if value is missing
                or invalid.
                not supported keys are ignored.
                If the file does not exist
                or an error occurs during parsing, a Config object with
                default values is returned.
        """

        parsed_config = self._parse()
        try:
            configs = Config(**parsed_config)
        except Exception as e:
            print(f"Error creating Config object: {e}")
            return Config()
        return configs
        return Config(**parsed_config)
        # return configs.model_dump()  #dict return


def main() -> None:
    parser = ConfigLoader("config.json")
    config = parser.get_config()
    print(config.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
=======
import json
from pathlib import Path
from config_class import Config


class Parser:
    """
    Read a JSON configuration file and build a Config from it.

    The file is JSON with one extension: comments starting with '#' are
    ignored. Missing or invalid values fall back to their defaults (a
    warning is printed for invalid ones) and unknown keys are ignored.
    If the file does not exist or an error occurs during parsing, a Config
    object with default values is returned.

    Args:
        file_path (str): Path to the configuration file to parse.

    Methods:
        get_config() -> Config: Parse the file and return a validated
            Config object.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path

    def _check_file(self) -> bool:
        """
        Check if the configuration file exists and is accessible.
        Returns:
            bool: True if the file exists and is accessible, False otherwise.
        """
        try:
            with open(self.file_path, 'r'):
                return True
        except FileNotFoundError:
            print("Error: The requested file does not exist.")
            return False
        except PermissionError:
            print("Error: You do not have the permissions to access the file.")
            return False
        except OSError as e:
            print(f"I/O error occurred: {e.strerror}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return False

    def _parse(self) -> dict:
        """
        Parse the configuration file, ignoring comments and returning a
        dictionary of all keys found in the config file.
        Returns:
            dict: The parsed configuration as a dictionary, if parsing is
                successful. If the file does not exist or an error occurs
                during parsing,
                an empty dictionary is returned.
        """
        if not self._check_file():
            print("Using default configuration.")
            return dict()

        lines = Path(self.file_path).read_text(encoding="utf-8").splitlines()
        cleaned_lines = [
            line for line in lines
            if not line.strip().startswith("#")
        ]
        cleaned_content = "\n".join(cleaned_lines)

        try:
            user_config: dict = json.loads(cleaned_content)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print("Using default configuration.")
            return dict()

        return user_config

    def get_config(self) -> Config:
        """
        Get the configuration as a Config object.
        Returns:
            Config: The configuration object, populated with values from
                the parsed configuration file or defaults if value is missing
                or invalid.
                not supported keys are ignored.
                If the file does not exist
                or an error occurs during parsing, a Config object with
                default values is returned.
        """

        parsed_config = self._parse()
        try:
            configs = Config(**parsed_config)
        except Exception as e:
            print(f"Error creating Config object: {e}")
            return Config()
        return configs
        # return configs.model_dump()  #dict return


def main() -> None:
    parser = Parser("config.json")
    config = parser.get_config()
    print(config.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
>>>>>>> origin/main
