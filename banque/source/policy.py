"""Rational lookup. Inputs are the actor's two private point values (digits)
and the public observations only. S means stand and N means natural.
Natural settlements and both Players having a natural precede these decisions.
"""
from pathlib import Path
from fractions import Fraction
import json
import sys
from secrets import randbelow
from functools import cache

HERE=Path(__file__).resolve().parent
B=['%d%d'%(a,b) for a in range(10) for b in range(a,10) if (a+b)%10<8]
P=['05','14','23','69','78']
signals=list("0123456789")+["S","N"]
@cache
def table(mode):
    if mode not in ('nash','safe'):raise ValueError('Choose nash or safe')
    return json.loads((HERE/(mode+'.json')).read_text())
def draw_chance(mode,seat,hand,*events):
    """First check the public terminal rules. Only query a pending decision."""
    obj=table(mode)
    if len(hand)!=2 or any(i not in '0123456789' for i in hand):raise ValueError('two point values required')
    h=''.join(sorted(hand))
    total=sum(map(int,h))%10
    if total>=8: raise ValueError('Natural has no decision')
    if len(events)!={'P1':0,'P2':1,'B':2}[seat]:raise ValueError('wrong observation count')
    e=[signals.index(str(v)) for v in events]
    if seat=='B':
        if e==[11,11]:raise ValueError('both natural')
        return Fraction(obj['z'][e[0]][e[1]][B.index(h)])
    if total!=5:return Fraction(int(total<5))
    row=obj['x'] if seat=='P1' else obj['y'][e[0]]
    return Fraction(row[P.index(h)])
def action(mode,seat,hand,*events):
    q=draw_chance(mode,seat,hand,*events)
    return 'draw' if randbelow(q.denominator)<q.numerator else 'stand'
def audit():
    from nash import read
    for mode in ('nash','safe'):
        x,y,z=read(HERE/(mode+'.json'))
        for a in range(10):
            for b in range(10):
                if (a+b)%10>=8:continue
                h=str(a)+str(b); k=''.join(sorted(h))
                def target(row):
                    return row[P.index(k)] if (a+b)%10==5 else int((a+b)%10<5)
                assert draw_chance(mode,'P1',h)==target(x)
                for s,u in enumerate(signals):
                    assert draw_chance(mode,'P2',h,u)==target(y[s])
                    for t,v in enumerate(signals):
                        if s+t<22:assert draw_chance(mode,'B',h,u,v)==z[s,t,B.index(k)]
        print('Lookup matches all decisions for',mode)
if __name__=='__main__':
    if len(sys.argv)==1:audit()
    else:
        q=draw_chance(*sys.argv[1:])
        print('draw',q,'=',format(float(q),'.10%'),'stand',1-q)
