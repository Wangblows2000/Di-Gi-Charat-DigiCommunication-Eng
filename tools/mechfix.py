"""Mechanical, wording-preserving fixes to script strings in new-data/DSC (skip files given with --skip).
- ShowSelMenu: drop the stray leading "!" the earlier translator put on the first choice (it shows in game).
- 「」/『』 corner quotes -> \\" ; " ・ " -> " / " ; line-initial "・" bullet -> "- " ; X・Y・Z abbreviations -> X.Y.Z.
- Rabi~En~Rose -> Rabi~en~Rose.
- Manual-break ShowTextBox strings with a line over 16 chars: re-wrap the same words greedily at 16 (keeps the
  translator's explicit paragraph breaks where a line ends in . ! ? ~ or ...).
usage: mechfix.py [--skip F ...] [--dry]"""
import os, re, sys

D = 'new-data/DSC'
args = sys.argv[1:]
dry = '--dry' in args
skip = set(a for a in args if a.endswith('.txt'))
W = 16


def vis_len(s):
    s = re.sub(r'\\x[0-9a-fA-F]{2}', '', s).replace('\\"', '"')
    s = re.sub(r'\$\d', 'XXXXXX', s)  # substitution: assume ~6 chars
    return len(s)


def rewrap(body):
    parts = body.split('\\n')
    if all(vis_len(p) <= W for p in parts):
        return body
    # each over-long segment is wrapped on its own; it absorbs following segments of the same sentence
    paras, cur = [], []
    for p in parts:
        if p == '':
            if cur: paras.append(' '.join(cur)); cur = []
            paras.append('')
            continue
        if cur and re.search(r'([.!?~]|\.\.\.)["\)]*$', cur[-1]):
            paras.append(' '.join(cur)); cur = []
        cur.append(p.strip())
    if cur: paras.append(' '.join(cur))
    out = []
    for para in paras:
        if para == '':
            out.append(''); continue
        words = para.split(' ')
        line = ''
        for w in words:
            if not line:
                line = w
            elif vis_len(line + ' ' + w) <= W:
                line += ' ' + w
            else:
                out.append(line); line = w
        out.append(line)
    return '\\n'.join(out)


def fix_body(cmd, body):
    b = body
    if cmd.startswith('ShowSelMenu') and b.startswith('!') and not b.startswith('!!') and not b.startswith('!?'):
        b = b[1:]
    b = re.sub(r'[「『]', '\\"', b)
    b = re.sub(r'[」』]', '\\"', b)
    b = b.replace(' ・ ', ' / ')
    b = re.sub(r'(^|\\n)・', r'\1- ', b)
    b = re.sub(r'(?<=[A-Za-z])・(?=[A-Za-z])', '.', b)
    b = b.replace('Rabi~En~Rose', 'Rabi~en~Rose')
    if cmd == 'ShowTextBox' and '\\n' in b:
        b = rewrap(b)
    return b


n = 0
for f in sorted(os.listdir(D)):
    if f in skip:
        continue
    p = os.path.join(D, f)
    t = open(p, encoding='utf-8', newline='').read()
    lines = t.split('\n')
    for i, line in enumerate(lines):
        if line.lstrip().startswith('#'):
            continue
        m = re.match(r'^(\s*)(\w+)(.*?)"((?:\\.|[^"\\])*)"(\s*)$', line.rstrip('\r'))
        if not m:
            continue
        cmd, body = m.group(2), m.group(4)
        nb = fix_body(cmd, body)
        if nb != body:
            cr = '\r' if line.endswith('\r') else ''
            new = f'{m.group(1)}{cmd}{m.group(3)}"{nb}"{m.group(5)}{cr}'
            if dry:
                print(f'{f}:{i+1}\n  - {body}\n  + {nb}')
            lines[i] = new
            n += 1
    if not dry:
        open(p, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
print(n, 'strings changed')
