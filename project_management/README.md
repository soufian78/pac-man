# Project Management Overview

Two-person project (42 curriculum), October to December 2026. Work was split by module between the two members.

## Team

| Member | Responsibilities |
|---|---|
| Soufian | Game engine: class schemas, ghost movements, cheat mode |
| Soundousse | Graphics and parsing: config loader and `Config`, level rendering, highscores, menus, packaging |

## Timeline

Each bar sits on the date the task was completed. Tasks marked "approx." only have an approximate date.

```mermaid
gantt
    title Pac-Man project timeline (2026)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Soufian (engine)
    Class schemas (approx.)           :done, s1, 2026-10-15, 1d
    Ghost movements                   :done, s2, 2026-11-07, 1d
    Cheat mode (approx.)              :done, s3, 2026-11-22, 1d
    section Soundousse (graphics, parsing)
    Config loader, Config and tests   :done, d1, 2026-11-06, 1d
    Level rendering                   :done, d2, 2026-11-07, 1d
    Highscores parsing and updating   :done, d3, 2026-11-08, 1d
    Menu and pause menu integration   :done, d4, 2026-12-12, 1d
    Packaging                         :done, d5, 2026-12-19, 1d
```

## Documents

- [tasks_progress.md](tasks_progress.md): task list with owner, date and status
- [project_analysis.md](project_analysis.md): scope and technical choices
- [risk_analysis.md](risk_analysis.md): risks and mitigations
- [acceptance_tests.md](acceptance_tests.md): feature test plan and bugs fixed
