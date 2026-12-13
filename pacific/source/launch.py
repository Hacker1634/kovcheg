"""Harbour pilot launch. A tiny clinker hull with forward wheelhouse and open aft seats."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from forms import *
iv='fff0d0'
fire='f66729'
blue='124459'
ink='152331'
metal='b6ccc9'
glass='1c667e'
# Local +X is the bow. At rest the boat fits the east side of the berth.
outline=[(-3.72,.80),(-3.49,1.02),(-1.32,1.14),(1.,1.1),(2.03,.96),(3.1,.56),(3.88,.085)]
outline+=[(x,-s) for x,s in reversed(outline)]
outline.reverse()
def contour(z,k):
    return [(x*k,y*k,z+max(0.,x-1.6)**2*.052) for x,y in outline]
for a,b,r,t,c in [(-.6,.15,.65,.89,ink),(.15,.55,.89,.98,fire),(.55,.65,.98,1.,iv),(.65,.87,1.,1.,fire),(.87,.91,1.,1.,iv)]:
    lo,hi=contour(a,r),contour(b,t)
    for i in range(len(hi)):quad(lo[i-1],lo[i],hi[i],hi[i-1],c,'paint')
g.add(hi,[tuple(range(len(hi)))],'a7aaa0')
for i in range(len(hi)):
    p,q=hi[i-1],hi[i]
    pipe(p,q,.112,ink,'base',8)
    def up(p,h):return (p[0],p[1],p[2]+h)
    if i and p[0]>-3.5:
        pipe(up(p,.4),up(q,.4),.026,iv,'paint',6)
        pipe(p,up(p,.4),.023,metal,'paint',6)
box(.53,0,1.16,2.95,1.65,.53,iv,'paint')
box(.53,0,1.91,2.82,1.6,1.04,glass,'glass')
for s in [-1,1]:
    box(.53,s*.829,1.25,2.94,.035,.15,blue)
    for x in [-.89,.12,1.03,1.93]:
        box(x,s*.803,1.91,.067,.067,1.07,iv)
    for z in [1.46,2.34]:box(.53,s*.798,z,2.91,.06,.053,iv)
    for i in range(3):
        x=-1.38-i*.69
        box(x,s*.55,1.04,.59,.56,.27,blue)
        box(x-.25,s*.55,1.29,.135,.55,.33,fire)
        box(x-.25,s*.55,1.36,.137,.557,.068,iv)
    for x in [-2.64,-.52,1.4]:
        pipe((x,s*1.11,1.),(x,s*1.16,.41),.112,iv,'base',8)
box(.53,0,2.41,3.21,1.92,.17,fire,'paint')
box(.53,0,2.505,3.05,1.84,.065,iv)
for x in [-.88,1.93]:box(x,0,1.91,.081,.066,1.02,iv)
for i in range(7):
    a=contour(.685,1.)[i]
    b=contour(.685,1.)[i+1]
    pipe(a,b,.055,ink,'paint',7)
for side in [-.44,.44]:
    zpipe(-3.75,side,.18,1.14,.28,ink,'paint',10,.21)
    zpipe(-3.75,side,.93,1.,.232,fire)
zpipe(.62,0,2.52,3.72,.046,blue)
zpipe(.62,0,3.65,3.79,.084,'5bfff9','detail_lamp')
box(.62,0,3.24,.12,.95,.072,iv)
zpipe(-.44,0,2.52,2.8,.22,blue)
zpipe(-.44,0,2.8,2.86,.24,iv)
for s in [-1,1]:
    zpipe(1.48,s*.51,2.55,2.74,.104,'68dffc','detail_lamp')
    zpipe(-.7,s*.82,2.35,3.17,.017,ink)
    for angle in range(12):
        def life(i):
            a=i*tau/12
            return (.53+.294*cos(a),s*.883,1.42+.294*sin(a))
        pipe(life(angle),life(angle+1),.072,fire if angle%3 else iv,'base',7)
g.flush('rescue_launch')
