"""Run an event script via the debug menu's Script Test and capture a shot after every A press.
usage: scripttour.py ROM SCRIPT_NO OUTDIR [--taps N] [--gap F] [--keys A] [--start K]
ROM must be a build; the debug menu is enabled on a temp copy (byte 0x1e86 = 0).
--start K: only save shots from tap K on. Writes OUTDIR/s<no>_<tap>.png and OUTDIR/sheet*.png.
Script numbers: work/scriptmap.tsv (no -> DSC file)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, 'gbarun', 'gbarun')


def main():
    a = sys.argv[1:]
    def opt(k, d):
        if k in a:
            i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    taps = int(opt('--taps', 60)); gap = int(opt('--gap', 45)); key = opt('--keys', 'A'); start = int(opt('--start', 0))
    rom, no, out = a[0], int(a[1]), a[2]
    os.makedirs(out, exist_ok=True)
    d = bytearray(open(rom, 'rb').read()); d[0x1e86] = 0
    tmp = os.path.join(out, '_dbg.gba'); open(tmp, 'wb').write(d)
    lines = ['wait 120', 'tap DOWN 15', 'tap DOWN 15', 'tap A 60', f'w16 0x20025fe {no}', f'w16 0x2002600 {no}', 'wait 2', 'tap A 120']
    shots = []
    for i in range(taps):
        lines.append(f'tap {key} {gap}')
        if i >= start:
            p = os.path.join(out, f's{no}_{i:03d}.png'); shots.append(p); lines.append(f'shot {p}')
    subprocess.run([G, tmp], input='\n'.join(lines) + '\n', text=True, check=True)
    os.remove(tmp)
    subprocess.run([sys.executable, os.path.join(HERE, 'mbmsheet.py'), os.path.join(out, f'sheet{no}'), *shots, '--cols', '6'], check=True)


if __name__ == '__main__':
    main()
