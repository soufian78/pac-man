"""High scores: a validated Pydantic model and a JSON file parser."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError, model_validator

MAX_SCORES = 10
MAX_NAME_LEN = 10
MAX_SCORE = 100_000_000

NAME_RULES = (f"Must be non-empty, max {MAX_NAME_LEN} characters,\n"
              "letters, digits and spaces only.")


class HighScores(BaseModel):
    """
    A Pydantic model for high scores with validation :
    - name: non-empty string, max 10 characters, alphanumeric and spaces only
        non duplicated names are allowed
    - score: non-negative integer and max 100000000
    max 10 scores are allowed, empy slots are allowed

    Every name is a key of the model and its score the value, so the JSON
    file is a flat object: {"BOB": 5400, "AAA": 1200}. Duplicated names
    cannot exist since they would be the same key.
    """

    model_config = ConfigDict(extra="allow")

    @model_validator(mode="after")
    def validate_scores(self) -> HighScores:
        """Check the number of scores, every name and every score."""
        entries = self.model_extra or {}
        if len(entries) > MAX_SCORES:
            raise ValueError(
                f"at most {MAX_SCORES} scores are allowed, "
                f"got {len(entries)}")
        for name, score in entries.items():
            if not HighScores.is_valid_name(name):
                raise ValueError(f"invalid name {name!r}. {NAME_RULES}")
            if not HighScores.is_valid_score(score):
                raise ValueError(
                    f"invalid score {score!r} for {name!r}. Must be an "
                    f"integer between 0 and {MAX_SCORE}")
        return self

    @model_validator(mode="after")
    def sort_scores(self) -> HighScores:
        """Rearrange the scores from the biggest to the smallest.

        Runs after validate_scores, so every score is a valid integer.
        Equal scores keep their original order.
        """
        entries = self.model_extra
        if entries:
            ordered = sorted(entries.items(), key=lambda e: e[1],
                             reverse=True)
            entries.clear()
            entries.update(ordered)
        return self

    @staticmethod
    def is_valid_name(name: Any) -> bool:
        """
        Non-blank string, max 10 characters, alphanumeric and spaces only.
        """
        return (isinstance(name, str)
                and bool(name.strip())
                and len(name) <= MAX_NAME_LEN
                and all(c.isalnum() or c == " " for c in name))

    @staticmethod
    def is_valid_score(score: Any) -> bool:
        """Integer (not bool) between 0 and MAX_SCORE."""
        return (isinstance(score, int)
                and not isinstance(score, bool)
                and 0 <= score <= MAX_SCORE)


class ScoresParser:
    """Load, validate and save the high scores JSON file."""

    def __init__(self, filename: str = "highscores.json") -> None:
        self.filename = filename
        self.scores: HighScores | None = self.load_scores()

    def load_scores(self) -> HighScores | None:
        """
        Load scores from the JSON file. A missing file means no scores yet.
        An unreadable or invalid file prints a warning and gives an empty
        HighScores, the program never crashes because of it.
        """
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                raw_scores = json.load(f)
            if not isinstance(raw_scores, dict):
                print(f"Error: {self.filename} must contain a JSON object.")
                return HighScores()
            if len(raw_scores) > MAX_SCORES:
                print(f"Warning: {self.filename} contains more than "
                      f"{MAX_SCORES} scores. Only the top {MAX_SCORES} will "
                      "be kept.")
                sorted_scores = dict(sorted(raw_scores.items(),
                                            key=lambda e: e[1], reverse=True))
                top_10 = dict(list(sorted_scores.items())[:MAX_SCORES])
                return HighScores(**top_10)
            else:
                return HighScores(**raw_scores)
        except FileNotFoundError:
            return HighScores()
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {self.filename}.")
        except ValidationError as error:
            print(f"Invalid scores in {self.filename}: "
                  f"{error.errors()[0]['msg']}")
        except (OSError, ValueError) as error:  # I/O error, bad encoding
            print(f"Cannot read {self.filename}: {error}")
        return None

    def check_name(self, name: str) -> bool:
        """
        Check if the name is valid (non-empty, max 10 characters,
        alphanumeric and spaces only). Duplicates are checked in add_score.
        """
        return HighScores.is_valid_name(name)

    def add_score(self, name: str, score: int) -> tuple[bool, str]:
        """
        Add a new score and save to the JSON file.
        Returns a tuple of (success: bool, message: str).
        success is True if the score was added, False otherwise.
        invalid name or already existing name
        (message is a string explaining the result )

        When the 10 slots are full, the new score replaces the lowest one
        if it is strictly higher, otherwise it is rejected.

        if current format is invalid, new entries are rejected and the file is
        not overwritten.
        """
        name = name.strip()
        self.scores = self.load_scores()  # reload in case of external changes
        if not self.check_name(name):
            return False, f"Invalid name. {NAME_RULES}"
        if not HighScores.is_valid_score(score):
            return False, (f"Invalid score. Must be an integer between 0 "
                           f"and {MAX_SCORE}.")
        if self.scores is None:
            return False, "Current scores are invalid. Cannot add new score."

        scores = dict(self.scores.model_extra or {})
        if name in scores:
            if score <= scores[name]:
                return False, f"{name} already has a score of {scores[name]}."
        elif len(scores) >= MAX_SCORES:
            if score <= min(scores.values()):
                return False, "Score too low for the top 10."
            del scores[min(scores, key=lambda key: scores[key])]
        scores[name] = score
        lowest_name = min(scores, key=lambda key: scores[key])
        if len(scores) > MAX_SCORES:
            del scores[lowest_name]
        try:
            new_scores = HighScores(**scores)  # validate the updated scores
        except ValidationError as error:
            return False, f"Invalid scores:\n{error.errors()[0]['msg']}"

        try:
            self._write(new_scores)
        except OSError as error:
            return False, f"Could not save scores:\n{error}"

        self.scores = new_scores
        return True, "Score added successfully."

    def _write(self, scores: HighScores) -> None:
        """Write the scores to the JSON file."""
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(scores.model_dump(), f, indent=2)


def main() -> None:
    """Test the HighScores model and ScoresParser."""
    parser = ScoresParser()
    print("Current scores:", parser.scores.model_extra)
    name = input("Enter a name: ")
    score_str = input("Enter a score: ")
    try:
        score = int(score_str)
    except ValueError:
        print("Invalid score. Must be an integer.")
        return
    success, message = parser.add_score(name, score)
    print(message)
    print("Updated scores:", parser.scores.model_extra)


if __name__ == "__main__":
    main()
