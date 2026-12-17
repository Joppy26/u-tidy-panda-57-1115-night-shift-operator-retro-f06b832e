# Night Shift Operator: Retro-Futuristic Mission Patch

[![make.fun](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Joppy26/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Joppy26/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

A circular space-agency style mission patch for an autonomous night-shift
AI operator, drawn entirely in code: a cream robot operator with a glowing
teal visor and a red antenna star, set against a striped retro sun, ringed
by a tilted teal orbit with a small satellite, inside a stitched cream rim.
Bold arc lettering reads NIGHT SHIFT OPERATOR / AUTONOMOUS UNIT in a
mid-century screen-print palette of navy, cream, orange, yellow and teal.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py entry.png  # or pass any output path
ENTRY_PNG=entry.png python3 main.py
```

Pure Python standard library only (no PIL, no network). The output is a
deterministic 1024x1024 PNG, byte-identical on every run.

## License

MIT. See [LICENSE](LICENSE).
