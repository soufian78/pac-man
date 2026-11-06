import json


class Parser:
    """
    A parser for reading and parsing configuration files into a dictionary.
    files are json files that may contain comments starting with '#' .
    args:
        file_path (str): The path to the configuration file to be parsed.
    """
    def __init__(self, file_path):
        self.file_path = file_path
        self.default_config = {
            "highscore_filename": "highscores.json",
            "levels": [
                {
                    "width": 28,
                    "height": 31
                },
                {
                    "width": 28,
                    "height": 31
                }
            ],
            "lives": 3,
            "pacgum": 42,
            "points_per_pacgum": 10,
            "points_per_super_pacgum": 50,
            "points_per_ghost": 200,
            "seed": 42,
            "level_max_time": 90
        }

    def _check_file_exists(self) -> bool:
        """
        Check if the configuration file exists and is accessible.
        Returns:
            bool: True if the file exists and is accessible, False otherwise.
        """
        try:
            with open(self.file_path, 'r') as f:
                return True
        except FileNotFoundError:
            print("Error: The requested file does not exist.")
            return False
        except PermissionError:
            print("Error: You do not have the required permissions to access this file.")
            return False
        except OSError as e:
            print(f"I/O error occurred: {e.strerror}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return False

    def parse(self) -> dict:
        """
        Parse the configuration file, ignoring comments and returning a
        dictionary of all keys found in the config file.
        Returns:
            dict: The parsed configuration as a dictionary, if parsing is
                successful. If the file does not exist or an error occurs
                during parsing,
                a dictionary containing the default configuration is returned.
        """
        if not self._check_file_exists():
            print("Using default configuration.")
            return self.default_config

        lines = self.file_path.read_text(encoding="utf-8").splitlines()
        cleaned_lines = [
            line for line in lines
            if not line.strip().startswith("#")
        ]
        cleaned_content = "\n".join(cleaned_lines)

        try:
            user_config = json.loads(cleaned_content)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print("Using default configuration.")
            return self.default_config

        return user_config
