#!/bin/sh
# Build the English ROM, make the xdelta patch, re-apply it to a fresh copy of the original and compare byte-for-byte.
set -e
cd "$(dirname "$0")/.."
ORIG="rom/DiGi Charat - DigiCommunication (J) [!].gba"
PATCH=release/Di_Gi_Charat_DigiCommunication_English.xdelta
echo "a5e2549851554af930b63638dce3c5005c3780f0c9c156303e250fec4f73a252  $ORIG" | sha256sum -c -
python3 -W ignore tools/gfxcheck.py > /dev/null
make t.gba
mkdir -p release work/rel
rm -f "$PATCH"
xdelta3 -e -9 -S djw -s "$ORIG" t.gba "$PATCH"
cp "$ORIG" work/rel/original_japanese.gba
rm -f work/rel/reconstructed_english.gba
xdelta3 -d -s work/rel/original_japanese.gba "$PATCH" work/rel/reconstructed_english.gba
cmp t.gba work/rel/reconstructed_english.gba
echo "patch OK: $(sha256sum "$PATCH" | cut -d' ' -f1)"
echo "english ROM sha256: $(sha256sum t.gba | cut -d' ' -f1)"
# smoke boot of the reconstructed ROM
printf 'wait 900\nshot work/rel/boot.png\n' | tools/gbarun/gbarun work/rel/reconstructed_english.gba
python3 -c "
from PIL import Image
im = Image.open('work/rel/boot.png').convert('L')
assert len(set(im.getdata())) > 8, 'boot screen blank'
print('boot OK')"
