"""Tour every mapped event script (one per DSC) with scripttour.py, 4 in parallel.
usage: tourall.py ROM OUTDIR"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
rom, out = sys.argv[1], sys.argv[2]
seen, jobs = set(), []
for line in open('work/scriptmap.tsv'):
    no, dsc = line.split()[:2]
    if dsc in seen:
        continue
    seen.add(dsc)
    n = open(f'new-data/DSC/{dsc}.txt', encoding='utf-8').read().count('ShowTextBox')
    jobs.append((int(no), dsc, min(n + 8, 140)))


def run(j):
    no, dsc, taps = j
    d = os.path.join(out, f'{no:03d}_{dsc}')
    if os.path.exists(os.path.join(d, f'sheet{no}')):
        return
    r = subprocess.run([sys.executable, 'tools/scripttour.py', rom, str(no), d, '--taps', str(taps), '--gap', '40'],
                       capture_output=True, text=True, timeout=900)
    print(no, dsc, taps, r.returncode, flush=True)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(run, jobs))
