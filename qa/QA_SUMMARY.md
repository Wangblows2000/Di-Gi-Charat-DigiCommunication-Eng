# Post-release QA

## Coverage
- **Event scripts:** all 187 mapped event scripts were run headless (mGBA) through the debug Script Test. That gave 374 contact sheets, about 7,000 frames, which 6 parallel reviewers checked.
  - 114 scripts played. These are story events, character scenes (Dejiko, Puchiko, Usada, Piyoko, Gema, Rik/Ky/Coo), holiday and seasonal events, minigame intros, job events and endings.
  - 73 shop/system scripts can't start outside the shop. Examples are the weekly settlement, work help, stock info and the job-change prompts. They got a static text check and an in-game shop play from a save.
- **Played from a real save:** title, main menu, new-game profile, name entry, shop, stock, equipment shop, work screen, special menu, a full week of shop days, day events, weekly results, day-change card, Extras, minigame select, rules cards, minigame HUDs, album, sound test.
- **Checked against the Japanese ROM:** suspect frames were compared with the original. For example, the box clipped at the screen corner in job events 121–721 is the same in the original, so it was not changed.

## Issues found and fixed
| Issue | Fix |
|---|---|
| Day-change title card still read "3日(日)" | The g48 glyphs and the date format now read "3/23 (Su)" |
| Weekly results "most popular item was nothi商品" (text ran past a 5-byte buffer) | Word changed to "none", which fits the buffer |
| Usada line mistranslated, and given Dejiko's "nyo" | "I wasn't praising you, I wasn't praising you..." |
| Puchiko sleep-talk "Wake .., nyu..." | "Wa...ke up, nyu..." |
| "I''m" (doubled apostrophe) | "I'm" |
| "Lady Pycola" typo | "Lady Pyocola" |

## Noted, not changed
- The 甘 armband in one CG is part of the original illustration.
- 単語テスト ("word test") is a debug-only label.
- The same straight `"` glyph is used for opening and closing quotes.
- In the original layout, the shop text box overlaps the money display during settlement.
- In the ranking list, rows slide across the screen edge by design.

## Release
These were ROM changes, so the patch was regenerated. It was re-applied to a fresh copy of the original, matched the build byte for byte, and passed a boot test. The original Japanese ROM is untouched (SHA-256 a5e2549851554af930b63638dce3c5005c3780f0c9c156303e250fec4f73a252).
- New patch SHA-256: d7f10def60616a115635631144ad5c2bab5baefb591ac1214e0aecd8add15a12
- Patched ROM SHA-256: f0cf8f1e894fe9281d8b73293dde6d195cdbf6de2ab6c03126045046e98ca7d3

## Showcase
`showcase/native` holds 23 emulator shots at 240x160. `showcase/x4` has the same shots at 4x nearest-neighbour. `showcase/contact_sheet.png` shows them all on one sheet.
