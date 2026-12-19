# Script brief (DSC files)

**User ruling (overrides anything below): stay faithful to the Japanese and to the existing fan translation's
voice. Do not rewrite existing English for style. No Americanized slang or embellishment ("totally", "run around
and have fun" padding, added jokes). Edit an existing line only for a clear error of meaning, a typo, a glossary
name, or a format fix, with the smallest change. New translations: plain, close to the Japanese, natural English.**

The scripts in `new-data/DSC/*.txt` (UTF-8, CRLF line endings — keep them) already have an English translation by an
earlier fan translator. Each string has the Japanese original in the `#` comment lines above it. Your job: make every
English line in your assigned files read like a professional official localization, faithful to the Japanese.

## Fix
- Mistranslations / lost meaning (compare with the Japanese comment every time). Keep jokes, puns and character voice.
- Unnatural, stiff or machine-like English; typos; grammar; inconsistent tense.
- Names and terms must match `glossary.md` exactly (e.g. Rik not Riku, Black Gema Gema Gang, Rabi~en~Rose/Usada).
- Verbal tics: Dejiko "nyo", Puchiko "nyu", Piyoko "pyo", Gema "gema" — as in the Japanese, not forced on every line.
- 「」 corner brackets -> straight double quotes written as \" inside the string. `・` -> use "/" or "&" or rephrase.
- Any remaining Japanese characters inside strings (not comments) must become English.

## Format rules (the build breaks or the box overflows otherwise)
- Only edit text inside the double quotes of `ShowTextBox`, `ShowSelMenu09`, `ShowSelMenu22`, `ShowTextPrompt` lines.
  Never change commands, numbers, comments, subscript structure or line endings.
- Keep control codes exactly: `\n` newline, `\x01`..`\x06`, `\x1a` colour codes (keep them around the same words),
  `$1`..`$9` substitutions (a name/word inserted at run time), `%s`/`%d`. Escape `"` as `\"`.
- Only characters encodable in Shift-JIS; prefer plain ASCII. No curly quotes, no em dashes (use "--" or "..."), no `~`
  except the existing "nyo~" style tildes, which are fine.
- Text box: 16 characters per line (6-px fixed font), automatic word wrap, up to 7 lines per page, then it pages on
  the A button. So: either write the string without `\n` and let it auto-wrap, or if you use `\n`, keep every line
  <= 16 characters (count `$N` as 8). Lines > 16 between `\n`s wrap mid-line and look broken.
- Selection menus (`ShowSelMenu09`): one choice per `\n`, keep each choice <= 16 characters, same number of choices.
- `ShowTextPrompt` titles: <= 16 characters.
- Keep strings that are identical in the Japanese identical in English too (many files are per-character copies).

## Process
1. Read your files in parts (offset/limit; whole-file Reads above ~4 KB return a stub).
2. Edit with the Edit tool only (no sed/python rewriting). Keep CRLF endings (the Edit tool preserves them).
3. When done, run `python3 tools/linelen.py --over 16 <your files>` and fix any manual-break line it reports, then
   `python3 tools/enc.py new-data/DSC new-data/text.txt build/DSC build/text.txt` must exit 0 (Shift-JIS check).
   Do not run make, do not commit.
4. Report in <= 10 lines: files done, notable fixes, anything unsure.
