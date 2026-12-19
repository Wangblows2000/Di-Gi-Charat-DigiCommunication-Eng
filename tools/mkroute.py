"""Write a gbarun script: continue from save, then N rounds of (mash A, shot).
usage: mkroute.py OUT.txt SHOTPREFIX ROUNDS [MASHCOUNT] [GAP]"""
import sys
out, pre, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
cnt = sys.argv[4] if len(sys.argv) > 4 else '5'
gap = sys.argv[5] if len(sys.argv) > 5 else '20'
L = ['wait 600', 'tap START 90', 'wait 200', 'tap START 120', 'wait 60', 'tap A 200']
for i in range(n):
    L += [f'mash A {cnt} {gap}', f'shot {pre}{i:03d}.png']
open(out, 'w').write('\n'.join(L) + '\n')
