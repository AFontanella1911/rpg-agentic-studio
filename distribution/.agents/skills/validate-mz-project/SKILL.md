---
name: validate-mz-project
description: Check RPG Maker MZ project structure and map references without editing game files.
---

From the game root run the [validator](scripts/validate.py) with Python 3.

```sh
python3 .agents/skills/validate-mz-project/scripts/validate.py .
```

For first-map or reference questions run the command once with `--summary`. It validates structure and reports the first registered map, count, start ID, unresolved start/parent/direct map-event transfers and a count of variable transfers. Unresolved static links return nonzero with JSON. A missing start is reported as null. Variable destinations, common events, scripts and plugins need separate evidence. Inspect individual files only for failures or questions outside this coverage.

The input directory must contain game.rmmzproject, data/System.json, data/MapInfos.json and the map JSON files referenced by positive integer IDs. Null slots are skipped.

Exit zero prints "Project structure and map references OK". A nonzero exit reports the first error, for example "data/Map001.json: expected a regular file". Report the path and reason. Do not repair files during validation. A pass leaves gameplay and other database references unverified.
