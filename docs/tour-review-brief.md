# Event-tour review brief (read-only visual QA)

Repo: English GBA fan translation of "Di Gi Charat: DigiCommunication". You review contact sheets from an automated
tour of event scripts. Read-only: never edit repo files except your own report.

Input: a chunk file `work/qa/review/chunkNN` listing tour dirs `work/qa/tour/<no>_<DSC>/`. Each dir has
`sheet<no>/sheet00.png` (and sheet01...), 6 columns of 240x160 shots, one per A press, labelled `s<no>_<tap>`.
Full-size single shots `s<no>_<tap>.png` sit in the dir: open one only to confirm a suspected issue.
The script source `new-data/DSC/<DSC>.txt` has English in `ShowTextBox "..."` lines and the original Japanese in
`#` comments above each: grep it to check a line's meaning when it looks wrong.

Tour artefacts, NOT bugs: the black "EventScript: no=N block=0" debug screen; the script restarting after it ends;
half-typed text (typewriter effect mid-draw); fades/black frames; silhouettes; repeated frames when waiting;
`$1`/names substituted with odd defaults (no save profile, e.g. "<NAME>", "<RESPECT>"); the shop HUD overlapping a box.

Report real problems only:
- Japanese text visible (kana/kanji) in dialogue, names, menus, graphics
- text overflowing / clipped by the box edge, overlapping other text, characters cut off
- broken wrapping (single word orphan lines mid-sentence are OK; words split mid-word are not), garbage glyphs, `\x`
  codes or `_x000D_`-style junk shown literally
- clear mistranslation vs the Japanese comment (wrong meaning, wrong speaker tic: Dejiko "nyo", Puchiko "nyu",
  Piyoko "pyo", Gema "gema"), wrong names vs glossary.md
- crashes/softlocks (screen frozen identical for the whole rest of a sheet while not on the debug screen), visual glitches

Write `work/qa/review/reportNN.md`: one line per issue: `<no>_<DSC> s<no>_<tap> | category | what you see | DSC line
or JP if known`. End with `checked: N dirs`. Be terse. Keep lines short. Do not list artefacts.
