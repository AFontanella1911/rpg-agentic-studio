# RPG Asset Studio

From an installed game root use Python 3.9 or newer. After authorization install Pillow in an external environment. Keep the environment outside the project.

```sh
python3 -m venv "$HOME/.venvs/rpg-assets"
source "$HOME/.venvs/rpg-assets/bin/activate"
python -m pip install -r studio/asset-studio/requirements.txt
python studio/asset-studio/studio.py serve
```

Open the printed loopback address. Use one writer at a time. Stop with Ctrl+C before using the CLI. Keep art/ private and out of game builds. The catalog belongs to the project. Back up art/ as a unit.

Drop a folder or choose Add folder. Alternatively put its contents under art/inbox/ and scan. Identity uses the relative name and file bytes. Paths with changed content become separate versions. Originals are stored by ID. Nested links are skipped. Maximum 32 MiB per file, 16 megapixels and 512 animation frames. Animated inputs are preview only.

Set creator, terms and rights individually. Crop uses zero-based pixels before color removal, grid selection, nearest-neighbor enlargement and transparent padding. For a character enter source cell size and one-based source columns and rows. Preview down, left, right and up. Inspect foot stability and edge contact. Save after checking motion. Reset clears transforms. Grid on Original uses source cells. Batch actions target checked files or the current file. Copy edits transfers transforms only. Rights and visual review remain individual.

Preview batch checks compatibility. Export PNG uses saved edits, produces new files in art/processed/ and refuses collisions. A $ prefix identifies a walking character. Leave engine imports to the Engineer with explicit owner approval.

```sh
python studio/asset-studio/studio.py scan
python studio/asset-studio/studio.py preview
python studio/asset-studio/studio.py export --ids ID1 ID2
```

Use IDs printed by scan. Without --ids the batch includes the entire library. Add --preset ID to try a saved transform for this run only. Nonzero exit means at least one entry needs review or failed. Check each result before retrying.
