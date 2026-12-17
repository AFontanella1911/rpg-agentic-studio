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

## Prepare a merchant

Verify the project and library shown at the top. Scan art/inbox/ or drop local files. The gallery suggests layouts from image size, alpha and naming. Unknown inputs need manual assessment. Nothing selects itself for export. Choose Single or 8 actors to correct the guess. Select a thumbnail to start a new extraction. The grid appears on the extracted frames. In the inspector click a pair of thumbnails to swap poses or directions.

Pick a coat color on the canvas, set the second color and click Replace. For a solid background pick its color then use it as background. Edges only removes connected background within the per-channel tolerance. Pencil and eraser work on the output poses before integer enlargement. Re-selecting a layout resets edits. Thumbnail swaps move strokes with their pose. Changing the numeric grid clears local strokes. Undo restores the previous state. Save the settings and motion review for CLI replay. Bulk presets skip different dimensions and locally corrected targets, and never transfer strokes. Check the export report for the proposed destination. Import requires a separate owner decision.

## Character lab · RPG Maker MZ

From the same local MZ server choose **Character lab**. Save library edits first. The lab reads saved settings and never changes the catalog. Keep one server open per project. Use Reload library after saving changes in the library tab.

1. Prepare transparent single-character sheets, three poses across and down, left, right, up as rows. Use the same cell dimensions and registered poses for all parts. A complete dressed sprite cannot expose the body underneath. Use a neutral base and separate art for alternate looks.
2. Select a body, optional outfit and optional hair in that draw order. A layer needs visible pixels and transparency in every pose. Choose a stable ASCII character ID for the filename. A hero and an NPC use the same procedure.
3. Preview at 1× and enlarged. Pause, scrub all three poses and inspect all four directions. Guides mark the lowest nontransparent pixel boundary of the base. Shadows or capes can affect this measurement. Check shoulders, hairline, hands and feet visually. A green grid check cannot detect incorrect poses or anatomical fit. Fix issues in the source transforms and reload. The lab never shifts or stretches a layer automatically.
4. Save JSON to remember the selection. Reloading resolves the same project IDs using **current** settings. Review again after any changes. The recipe and staged PNG metadata include source names, terms and settings. Keep both private.
5. Check each layer's rights in the library, including motion review when requested. Confirm the full composite and stage it. The output is a new `art/processed/$ID-hash.png` with a `studio.recipe` PNG text entry. Existing files are never replaced. Independently approve the resulting sheet before any handoff to an engine writer.

For a two-outfit comparison keep the same body and hair, change only Outfit and inspect both exports at the intended game scale. For a second NPC choose a new ID and a different combination. Runtime equipment switching, portrait layers, battle poses and in-game customization require separate game integration.
