PAC-MAN

HOW TO RUN
  Linux / macOS:  ./pac-man.sh
                  (or: ./pac-man config.json)

  The game takes one argument, the configuration file (see below for specifications).
  If the file is missing or invalid, a message is printed and default values are used.
  Highscores are saved in highscores.json, in the folder the game is started from.

CONTROLS
  * Main Menu:
  SPACE to start
  ESC to quit
  * Levels:
  Arrow keys or WASD   move
  F1                   cheat mode on/off
  Cheat mode keys (F1 must be on first):
    F2   invincibility          F5   +1 life
    F3   skip level             F6   fast player
    F4   freeze ghosts (or F)
  P to pause
  * Pause menu:
  M to return to Menu
  P to resume
  * Win/Lose:
  ENTER to save score with name
  ESC to return to Menu without saving score

HOW TO PLAY
  Eat all pacgums to clear the level. Super-pacgums in the corners make
  the ghosts edible for a short time. A ghost touching you costs one life.
  Clear every level to win. Run out of lives or time and the game is over.
  At the end, enter your name (10 characters max, letters, digits and
  spaces) to save your score.

CONFIGURATION (config.json)
  Lines starting with # are comments.
  highscore_filename        file where scores are stored
  levels                    list of mazes, each with width and height
  lives                     starting lives
  pacgum                    number of pacgums
  points_per_pacgum         score for a pacgum
  points_per_super_pacgum   score for a super-pacgum
  points_per_ghost          score for an eaten ghost
  seed                      maze seed for level 1
  level_max_time            seconds allowed per level
