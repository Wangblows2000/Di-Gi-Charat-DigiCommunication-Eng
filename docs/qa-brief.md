# In-game QA brief

Emulator: `tools/gbarun/gbarun ROM [-s SAVEFILE] < script` (headless mGBA, ~2000 fps). Script lines:
`wait N` | `hold KEYS N` | `tap KEYS [N]` (hold 4 frames, then N idle frames, default 20) | `mash KEYS COUNT GAP` |
`shot FILE.png` | `save FILE.ss` / `load FILE.ss` (savestates) | `w8/w16/w32 ADDR VAL` | `r32 ADDR` | `dump ADDR LEN FILE` | `reset`.
KEYS: A B SEL START L R UP DOWN LEFT RIGHT joined with `+`. Menus need ~40 idle frames after a press before the next.
Contact sheets: `python3 tools/mbmsheet.py OUTDIR shots... --cols 6`. Zoom a crop with PIL if needed.
Always copy the save file you use into work/ first; never write into crash-saves/.

Build: `make t.gba` (the ROM under test is `t.gba`; never modify rom/).

Ways in:
- Title: `wait 600`, `tap START 90`, `wait 200`, `tap START 120` -> main menu (bubbles; LEFT/RIGHT rotate, A select).
- Mid-game save: `cp crash-saves/02.sav work/qa/mid.sav` and pass `-s work/qa/mid.sav`; choose Continue in the main menu
  to reach the shop (day calendar, Work / Stock / Special / Open Shop menu etc.).
- Debug menu: write a copy of the ROM with byte 0x1E86 = 0x00; at boot a list appears (UP/DOWN, A):
  Test, Sound Test, Script Test, Chain Test, Event Test, Face Test, Set ClearFlag, Set MinigameFlag, Set CG Flag,
  Set SP Flag, Init BackupRAM, MAIN, MAP.
- Any event script: `python3 tools/scripttour.py t.gba <no> OUTDIR --taps N [--start K]` (no -> DSC file in
  work/scriptmap.tsv).

What to report (one line each, with the shot path): any Japanese text or graphic still visible; clipped, overlapping
or garbled text; wrong colours/palettes or corrupted graphics; English that reads wrong in context; crashes/freezes.
Write findings to the report file named in your dispatch. Keep shots under work/qa/.
