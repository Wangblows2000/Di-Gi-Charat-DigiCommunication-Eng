# Di Gi Charat: DigiCommunication — English Translation Patch

<img width="1030" height="1010" alt="collage" src="https://github.com/user-attachments/assets/0e9662d3-bf94-4037-832f-70e59604fd4d" />

English translation of the Game Boy Advance game *Di Gi Charat: DigiCommunication* (デ・ジ・キャラット でじこミュニケーション, Broccoli, 2002).
https://github.com/Wangblows2000/Di-Gi-Charat-DigiCommunication-Eng/blob/main/release/Di_Gi_Charat_DigiCommunication_English.xdelta

## Required original ROM

| | |
|---|---|
| Game | Di Gi Charat: DigiCommunication (Japan) |
| Size | 8,388,608 bytes |
| SHA-256 | `a5e2549851554af930b63638dce3c5005c3780f0c9c156303e250fec4f73a252` |
| SHA-1 | `35f9fa0305de3382aa6fb01f14baa9419ffa5349` |

## Applying the patch

Patch file: `release/Di_Gi_Charat_DigiCommunication_English.xdelta` (xdelta3 / VCDIFF).

- Patch SHA-256: `d7f10def60616a115635631144ad5c2bab5baefb591ac1214e0aecd8add15a12`
- Patched ROM SHA-256: `f0cf8f1e894fe9281d8b73293dde6d195cdbf6de2ab6c03126045046e98ca7d3`

```bash
xdelta3 -d -s original_japanese.gba Di_Gi_Charat_DigiCommunication_English.xdelta Di_Gi_Charat_DigiCommunication_English.gba
```

GUI alternatives: Delta Patcher, or the web patcher at romhacking tools sites that accept xdelta. Play with mGBA or any accurate GBA emulator.

## What is translated

- All story dialogue, event scripts, minigame chatter and menus (Shift-JIS script resources, auto word-wrap and English name entry by karmic64's hacks).
- Miscellaneous strings: shop log, rankings, item and event names, staff credits and cast.
- Graphics: title logo, main-menu and shop bubble icons, buttons, minigame instruction screens, result stamps, fair banners, status panels and profile cards.

Not translated: voice clips (Japanese audio).

## Credits

- Hacking tools, script insertion, word-wrap and English text-entry hacks: **karmic64** ([di-gi-charat-hacktools](https://github.com/karmic64/di-gi-charat-hacktools)).
- Original script translation: the translator working with karmic64 (albatross).
- Completion, untranslated-line translation, misc strings, graphics localization, QA and patch: this project.

## Building from source

Requires gcc, libpng, flex, armips, python3 with Pillow, xdelta3. Put the original ROM at `rom/DiGi Charat - DigiCommunication (J) [!].gba`, then:

```bash
make bin/build bin/extract hacks rip-all
tools/release.sh
```

Script sources are `new-data/DSC/*.txt` and `new-data/text.txt` (UTF-8; converted to Shift-JIS at build time). Redrawn graphics are `new-data/MBM/*.png`, generated from `gfx/specs/*.json` and `gfx/scripts/`.

No ROM data is distributed in this repository.
