"""Revert script-polish edits in new-data/DSC to the committed (original fan) translation, line by line,
keeping only lines whose committed version was an untranslated "!!! ..." placeholder.
Saves the reverted agent versions to work/agent_polish/ for reference."""
import os, subprocess, shutil

D = 'new-data/DSC'
os.makedirs('work/agent_polish', exist_ok=True)
kept = rev = 0
for f in sorted(os.listdir(D)):
    p = os.path.join(D, f)
    head = subprocess.run(['git', 'show', f'HEAD:{p}'], capture_output=True).stdout.decode('utf-8')
    cur = open(p, encoding='utf-8', newline='').read()
    if head == cur:
        continue
    shutil.copy(p, os.path.join('work/agent_polish', f))
    hl, cl = head.split('\n'), cur.split('\n')
    assert len(hl) == len(cl), f
    out = []
    for a, b in zip(hl, cl):
        if a != b and '"!!! ' in a:
            out.append(b); kept += 1
        else:
            if a != b:
                rev += 1
            out.append(a)
    open(p, 'w', encoding='utf-8', newline='').write('\n'.join(out))
print('kept placeholder translations', kept, 'reverted', rev)
