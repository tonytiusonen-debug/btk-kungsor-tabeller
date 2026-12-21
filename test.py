from tabell import *
from copy import deepcopy
for n,rows in base.items():
    check(rows,rows)
    for col,val in [(2,'0'),(8,'98'),(1,'Fel lag')]:
        bad=deepcopy(rows)
        bad[0][col]=val
        try: check(bad,rows)
        except ValueError: pass
        else: raise AssertionError(col)
    newer=deepcopy(rows)
    for i in [0,1]:
        for col in [2,4,8]: newer[i][col]=str(int(newer[i][col])+1)
    check(newer,rows)
    try: check(rows,newer)
    except ValueError: pass
    else: raise AssertionError('Äldre data godkändes')
print('OK')
