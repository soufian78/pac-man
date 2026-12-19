# Acceptance Test Plan

| ID | Feature | Steps | Expected | Result |
|---|---|---|---|---|
| T1 | Launch | Run with a valid config, then with none or two arguments | Game starts; otherwise a usage message, no traceback | ☐ |
| T2 | Config comments | Add `#` lines to the config | Lines ignored | ☐ |
| T3 | Invalid config | Set `lives` to 0 and remove the file | Warning and defaults; no crash | ☐ |
| T4 | Levels | Check level 1 twice, then level 2 | Level 1 identical each run; later levels random | ☐ |
| T5 | Layout | Start a level | 4 ghosts in corners, 4 super-pacgums in corners, player in the middle | ☐ |
| T6 | Movement | Use arrows and WASD | Moves in corridors only; no wall crossing | ☐ |
| T7 | Pacgum scoring | Eat a pacgum and a super-pacgum | Score +X and +Y; ghosts turn edible | ☐ |
| T8 | Ghosts | Wait, then eat an edible ghost | Chase when normal, flee when edible; +Z; respawn after 5 s | ☐ |
| T9 | Lives | Touch a ghost | Life lost, respawn in the middle; game over at 0 | ☐ |
| T10 | Timer | Let the time run out | Game over | ☐ |
| T11 | Level progression | Eat all pacgums | Next level; score and lives kept; win after the last level | ☐ |
| T12 | Pause | Press `P`, resume, then `M` | Game freezes and resumes; `M` returns to the menu | ☐ |
| T13 | Cheat mode | `F1`, then `F2` to `F6` | Each cheat works; announced on screen | ☐ |
| T14 | Highscores | Finish with a valid name, then an invalid one | Saved and shown in the menu; invalid name rejected | ☐ |
| T15 | Corrupt highscore file | Break the JSON, finish a game | Warning, file not overwritten, game continues | ☐ |
| T16 | Packaged build | Unzip on a clean machine, run `./pac-man.sh` | Menu appears; scores saved | ☐ |

## Bugs found and fixed

| Bug | Fix |
|---|---|
| A broken highscore file was replaced by new valid data | `add_score` now reloads the file and rejects the new score if it is invalid |
| Packaged build needed the config path as an argument | `pac-man.sh` launcher passes `config.json` |
