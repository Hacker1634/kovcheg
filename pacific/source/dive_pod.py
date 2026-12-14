"""Glubina • open dry dock and observation pod. Units are metres above the lab deck."""
from forms import g, box, line, pipe, quad, cos, sin, tau, pi, linear

E, L = 'paint', 'biolight'
INK, BLUE, TEAL = '081e31', '16455a', '027e8c'
GOLD, SUN, EDGE = 'bb7626', 'ffb324', 'ffde76'
ICE, WHITE, STEEL = '64fdf0', 'fcf4d7', '7699a4'


def arch(y, w, h):
    # A straight jamb below the equator keeps the entire threshold passable.
    return [(w,y,0)]+[(w*cos(pi*i/32),y,1.61+(h-1.61)*sin(pi*i/32))
                      for i in range(33)]+[(-w,y,0)]


def shell(*sections):
    for (y,w,h,c,*mat),(v,a,b,*_) in zip(sections,sections[1:]):
        rim = arch(y,w,h)
        n = len(rim)
        g.add(rim+arch(v,a,b), [(i,i+1,i+1+n,i+n) for i in range(n-1)],
              c,True,mat[0] if mat else E)


def dial(x,y,z,r,c,ma=E,n=24):
    verts=[(x+r*cos(tau*i/n),y,z+r*sin(tau*i/n)) for i in range(n)]
    g.add(verts,[tuple(range(n))],c,False,ma)


def hoop(x,y,z,r,width,c,ma=E,n=36):
    v=[(x+a*cos(tau*i/n),y,z+a*sin(tau*i/n))
       for a in (r,r-width) for i in range(n)]
    g.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,False,ma)


def lettering():
    # A monoline Cyrillic stencil, independent of fonts on the export machine.
    glyphs = [
        [[(0,0),(0,6),(4,6)]],
        [[(0,0),(1,1),(1,6),(4,6),(4,0)]],
        [[(0,6),(2,2),(4,6)],[(2,2),(1,0),(0,0)]],
        [[(4,6),(0,6),(0,0),(3,0),(4,1),(4,2),(3,3),(0,3)]],
        [[(0,6),(0,0),(4,6),(4,0)]],
        [[(0,0),(0,6)],[(0,3),(4,3)],[(4,0),(4,6)]],
        [[(0,0),(1.6,6),(2.4,6),(4,0)],[(.65,2),(3.35,2)]],
    ]
    box(0,117.419,2.965,1.51,.086,.293,GOLD,E)
    box(0,117.368,2.965,1.47,.035,.25,INK,E)
    for i,paths in enumerate(glyphs):
        for path in paths:
            for (a,b),(c,d) in zip(path,path[1:]):
                x=-.618+i*.187+a*.029
                z=2.885+b*.027
                u=(c-a)*.029
                v=(d-b)*.027
                k=.011/(u*u+v*v)**.5
                pts=[(x+u*t+k*(m*v+p*u),117.347,z+v*t+k*(-m*u+p*v))
                     for t,p,m in [(0,-1,1),(1,1,1),(1,1,-1),(0,-1,-1)]]
                g.add(pts,[(0,1,2,3)],WHITE,False,L)


def viewport():
    # Multi-layer pressure window over the underwater sill.
    box(0,120.763,1.48,3.54,.07,2.94,BLUE,E)
    x,y,z=0,120.695,1.58
    dial(x,y,z,1.392,INK,E,48)
    hoop(x,y-.01,z,1.36,.083,GOLD,E,48)
    hoop(x,y-.02,z,1.28,.032,ICE,L,48)
    hoop(x,y-.03,z,1.237,.039,STEEL,E,48)
    n=48
    v=[(1.2*cos(tau*i/n),y-.04,z+1.2*sin(tau*i/n)) for i in range(n)]
    g.add(v,[tuple(range(n))],INK,False,E)
    g.geo[E][2][-n:]=[(*linear('43cef3' if h>2.42 else '0667a2' if h>1.55 else '032e52'),1.)
                      for _,_,h in v]
    for i in range(16):
        a=i*tau/16
        dial(1.32*cos(a),y-.053,z+1.32*sin(a),.024,WHITE,E,6)
    for i in range(15):
        a=.31+i*1.52
        u=.84*cos(a)
        h=2.14+.24*sin(a*1.2)
        r=.02+.016*cos(i*.77)
        pts=[(u+r*dx,y-.067,h+r*dz) for dx,dz in [(-2,0),(0,-.8),(1.5,0),(0,.7),(-3,1),(-3,-1)]]
        g.add(pts,[(0,1,2,3),(0,4,5)],BLUE)
    dial(0,y-.078,z,1.2,'75d8ec','bioglass',48)
    for s in (-1,1):
        a=s*1.33
        for i in range(3):
            line([(a,120.58,1.84+i*.175),(s*1.51,120.24,2.04+i*.175),
                  (s*1.52,118.16,2.04+i*.175)],.031,STEEL if i!=1 else SUN,E)


def terminal():
    # Pedestal, angled switchboard and sonar plot.
    y=119.985
    box(0,y,.147,1.61,.511,.24,INK,E)
    box(0,y,.537,1.29,.34,.748,BLUE,E)
    for i in range(6):
        box(0,y-.185,.383+i*.063,.69,.031,.033,INK,E)
    for s in (-1,1):
        box(s*.58,y-.152,.553,.065,.09,.59,ICE,L)
        box(s*.754,y,.534,.136,.397,.824,SUN,E)
    box(0,y,.969,1.86,.646,.144,INK,E,slope=.3)
    box(0,y,1.048,1.821,.62,.045,STEEL,E,slope=.3)
    box(0,y,1.082,1.778,.596,.039,BLUE,E,slope=.3)
    for j in range(3):
        for i in range(10):
            box((i-4.5)*.081,119.765+j*.077,1.054+j*.023,.069,.061,.027,
                WHITE if i<8 else ICE if j==1 else SUN,L if i==8 else E,slope=.3)
    for s in (-1,1):
        x=s*.651
        for r,z,c in [(.15,1.084,INK),(.126,1.105,GOLD),(.098,1.135,'e54938' if s<0 else ICE)]:
            pipe((x,119.87,z-.03),(x,119.87,z),r,c,L if c==ICE else E,16)
    box(0,120.196,1.494,1.734,.166,.956,SUN,E)
    box(0,120.099,1.494,1.656,.068,.903,INK,E)
    box(0,120.052,1.519,1.545,.043,.727,'052c42',E)
    for i in range(-3,4):
        box(0,120.026,1.523+i*.09,1.52,.005,.005,BLUE,E)
    for i in range(15):
        box((i-7)*.101,120.026,1.523,.005,.005,.69,BLUE,E)
    for radius in (.107,.208,.31):
        hoop(-.235,120.018,1.52,radius,.007,ICE,L)
    for dx,dz in ((-.103,.08),(.153,.16),(-.012,-.06)):
        dial(-.235+dx,120.009,1.52+dz,.017,ICE,L,8)
    line([(-.235,120.01,1.52),(-.021,120.01,1.733)],.006,ICE,L,5)
    for i in range(10):
        h=.07+.14*(1+sin(i*.823))*.5
        box(.205+i*.051,120.017,1.257+h*.5,.029,.012,h,SUN if i==6 else ICE,L)
    for i in range(3):
        box(.425,120.017,1.764-i*.047,.461,.012,.017,ICE,L)
    for s in (-1,1):
        line([(s*.88,119.699,.949),(s*.96,119.733,1.207),
              (s*.96,120.136,1.342),(s*.842,120.214,1.223)],.029,GOLD,E)


def dive_pod():
    shell((120.75,2.1,3.12,TEAL),(120.31,2.32,3.158,GOLD),
          (118.25,2.32,3.158,SUN),(117.86,2.27,3.151,SUN),
          (117.666,2.141,3.128,EDGE),(117.591,2.014,3.11,SUN),
          (117.55,1.891,3.086,INK),(117.562,1.838,3.064,GOLD),
          (117.444,1.788,3.042,EDGE),(117.419,1.746,3.016,BLUE),
          (117.418,1.536,2.868,ICE,L),(117.417,1.488,2.829,INK),
          (117.469,1.439,2.794,STEEL),(117.752,1.439,2.794,TEAL),
          (117.903,1.585,2.947,BLUE),(120.726,1.585,2.947,BLUE))
    for i in range(19):
        if 6<i<12:continue
        a=pi*i/18
        x,z=1.644*cos(a),1.61+1.33*sin(a)
        dial(x,117.412,z,.054,INK,E,12)
        dial(x,117.407,z,.039,STEEL,E,6)
    lettering()
    box(0,119.074,.014,2.862,3.284,.026,INK,E)
    for i in range(13):
        box(0,117.575+i*.237,.034,2.745,.217,.015,BLUE,E)
    for j in range(3):
        y=117.735+j*.433
        quad((0,y+.093,.046),(0,y+.139,.046),(-.203,y+.046,.046),(-.203,y,.046),ICE,L)
        quad((0,y+.093,.046),(.203,y,.046),(.203,y+.046,.046),(0,y+.139,.046),ICE,L)
    for y in (118.243,119.476,120.528):
        shell((y-.065,1.59,2.954,INK),(y-.056,1.541,2.914,GOLD),
              (y-.029,1.515,2.894,ICE,L),(y+.029,1.515,2.894,GOLD),
              (y+.056,1.541,2.914,INK),(y+.065,1.59,2.954,INK))
    for s in (-1,1):
        box(s*1.177,119.094,.049,.048,3.244,.018,ICE,L)
        box(s*2.114,119.194,.127,1.169,3.124,.244,INK,E)
        box(s*2.114,119.194,.28,1.127,3.073,.089,GOLD,E)
        x=s*2.334
        for z,r in ((.901,.424),(1.987,.333)):
            # Shrouded propulsor and integrated observation lamp.
            pipe((x,120.699,z),(x,117.941,z),r,SUN,E,24)
            pipe((x,117.938,z),(x,117.654,z),r,GOLD,E,24,r*.935)
            dial(x,117.65,z,r*.937,INK)
            hoop(x,117.646,z,r*.92,.038,WHITE)
            if z>1:
                dial(x,117.639,z,r*.722,ICE,L)
                dial(x,117.631,z,r*.544,WHITE,L)
            else:
                for i in range(7):
                    a=i*tau/7
                    v=[(x+u*cos(a+b),117.62,z+u*sin(a+b))
                       for u,b in ((.061,0),(.312,.21),(.31,.59),(.08,.54))]
                    g.add(v,[(0,1,2,3)],STEEL,False,E)
                dial(x,117.61,z,.113,TEAL)
                dial(x,117.606,z,.075,SUN)
        line([(s*1.928,117.705,.495),(s*1.928,117.402,.651),
              (s*1.928,117.402,1.779),(s*1.928,117.705,1.963)],.036,WHITE,E)
        for z in (.488,1.069):
            box(s*1.637,117.411,z,.142,.054,.21,GOLD,E)
            box(s*1.637,117.38,z,.074,.025,.137,WHITE,E)
    viewport()
    terminal()
