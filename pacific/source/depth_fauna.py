"""Build the marine life for Depth. Run with stock Python, no DCC required.

The coordinates are metres, Y up, X forward. All pigments are baked as
linear vertex colours. Fins and tentacles are actual volumes, so distant
silhouettes and close views use the same geometry.
"""
import json
import struct
import sys
from array import array
from math import cos, sin, sqrt, pi, tau
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "game/art"


def add(a, b):
    return tuple(i+j for i,j in zip(a,b))


def sub(a, b):
    return tuple(i-j for i,j in zip(a,b))


def scale(a, k):
    return tuple(i*k for i in a)


def dot(a,b):
    return sum(i*j for i,j in zip(a,b))


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def unit(a):
    return scale(a, 1/max(1e-14,sqrt(dot(a,a))))


def tint(hexcode):
    return tuple(((hexcode >> s & 255) / 255)**2.2 for s in (16,8,0))


def mix(a, b, t):
    return add(scale(a,1-t),scale(b,t))


def ease(a,b,x):
    v = min(1,max(0,(x-a)/(b-a)))
    return v*v*(3-2*v)


def sample(table, x):
    """Cubic interpolation through irregularly spaced sections."""
    i = 0
    while i < len(table)-2 and table[i+1][0] < x:
        i += 1
    a,b,c,d = (table[max(0,i-1)], table[i], table[i+1],
               table[min(len(table)-1,i+2)])
    delta = c[0]-b[0]
    t = min(1,max(0,(x-b[0])/delta))
    m = scale(sub(c,a),delta/(c[0]-a[0]))
    n = scale(sub(d,b),delta/(d[0]-b[0]))
    return add(mix(b,c,t*t*(3-2*t)),add(scale(m,t*(1-t)**2),scale(n,-t*t*(1-t))))[1:]


class Mesh:
    def __init__(self):
        self.pos, self.rgb, self.faces = [], [], []

    def vertex(self, p, color):
        self.pos.append(p)
        self.rgb.append(tuple(min(1,max(0,c)) for c in color))
        return len(self.pos)-1

    def surface(self, steps, sides, point, reverse=False, cap=True):
        prev = []
        for i in range(steps+1):
            row = [self.vertex(*point(i/steps,tau*j/sides)) for j in range(sides)]
            if prev:
                for j in range(sides):
                    a,b,c,d = prev[j-1], row[j-1], row[j], prev[j]
                    self.faces.extend(((a,c,b),(a,d,c)) if reverse else ((a,b,c),(a,c,d)))
            if cap and i in (0,steps):
                end = row[::-1] if (i==steps) != reverse else row
                for j in range(1,len(end)-1):
                    self.faces.append((end[0],end[j],end[j+1]))
            prev = row

    def bead(self, center, radii, color, sides=10):
        def patch(u,t):
            a = (u-.5)*(pi-.06)
            p = cos(a)*cos(t),sin(a),cos(a)*sin(t)
            return add(center,tuple(r*v for r,v in zip(radii,p))),color
        self.surface(max(4,sides//2),sides,patch)

    def thread(self, points, radius, color, sides=6):
        axes = []
        for i,pt in enumerate(points):
            tangent = unit(sub(points[min(i+1,len(points)-1)],points[max(i-1,0)]))
            a = axes[-1][0] if axes else ((0,1,0) if abs(tangent[1])<.8 else (1,0,0))
            a = unit(sub(a,scale(tangent,dot(tangent,a))))
            axes.append((a,cross(a,tangent)))
        def patch(u,t):
            j = round(u*(len(points)-1))
            a,b = axes[j]
            r = radius(u) if callable(radius) else radius
            c = color(u) if callable(color) else color
            return add(points[j],add(scale(a,r*cos(t)),scale(b,r*sin(t)))),c
        self.surface(len(points)-1,sides,patch)

    def sail(self, table, color, steps=12, sides=12, sign=1):
        # Rows: absolute height, aft edge, leading edge, half thickness.
        def patch(u,t):
            y = table[0][0]+u*(table[-1][0]-table[0][0])
            a,b,r = sample(table,y)
            return ((a+b+(b-a)*cos(t))*.5,sign*y,r*sin(t)),color
        self.surface(steps,sides,patch,sign<0)

    def write(self, name):
        node = "dive_"+name
        normals = [(0.,0.,0.)]*len(self.pos)
        for a,b,c in self.faces:
            n = cross(sub(self.pos[b],self.pos[a]),sub(self.pos[c],self.pos[a]))
            for i in (a,b,c):
                normals[i] = add(normals[i],n)
        normals = list(map(unit,normals))
        assert all(dot(n,n)>.99 for n in normals)
        data = bytearray()
        views, acc = [], []
        def block(values, typ, code="f"):
            while len(data)%4:
                data.append(0)
            buf = array(code,(v for row in values for v in row))
            if sys.byteorder != "little":
                buf.byteswap()
            views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(buf)*buf.itemsize,
                              target=34962 if code=="f" else 34963))
            data.extend(buf.tobytes())
            acc.append(dict(bufferView=len(views)-1,componentType={"f":5126,"H":5123,"I":5125}[code],
                            count=len(values) if typ=="VEC3" else len(buf),type=typ))
            return len(acc)-1
        attr = dict(POSITION=block(self.pos,"VEC3"), NORMAL=block(normals,"VEC3"),
                    COLOR_0=block(self.rgb,"VEC3"))
        acc[0].update(min=list(map(min,zip(*self.pos))),max=list(map(max,zip(*self.pos))))
        idx = block(self.faces,"SCALAR","H" if len(self.pos)<65536 else "I")
        mat = dict(name=node,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.61))
        mesh = dict(name=node,primitives=[dict(attributes=attr,indices=idx,material=0)])
        doc = dict(asset=dict(version="2.0"), scenes=[dict(nodes=[0])],scene=0,
                   nodes=[dict(name=node,mesh=0)],materials=[mat],meshes=[mesh],accessors=acc,
                   buffers=[dict(byteLength=len(data))],bufferViews=views)
        head = json.dumps(doc,separators=(",",":")).encode()
        head += b" "*(-len(head)%4)
        data.extend(b"\0"*(-len(data)%4))
        payload = struct.pack("<4sII",b"glTF",2,28+len(head)+len(data))
        payload += struct.pack("<I4s",len(head),b"JSON")+head
        payload += struct.pack("<I4s",len(data),b"BIN\0")+data
        (OUT/(node+".glb")).write_bytes(payload)
        print(node,len(self.faces),"tris",len(payload),"bytes",*[tuple(round(n,3) for n in acc[0][k]) for k in ("min","max")])


silver = tint(0xd5e5e3)
ink = tint(0x0b1626)
white = tint(0xf7fffc)


def whale():
    m = Mesh()
    dark = tint(0x20364b)
    flank = tint(0x45657b)
    slate = tint(0x698595)
    # x, dorsal surface, ventral surface, half beam.
    stations = [
        (-5.18,.12,.02,.025),(-4.82,.31,-.12,.25),(-4.25,.36,-.22,.205),
        (-3.5,.51,-.39,.31),(-2.6,.79,-.56,.45),(-1.7,.92,-.76,.655),
        (-.25,1.10,-1.03,.86),(1.2,1.14,-1.12,.94),(2.3,1.08,-1.07,.955),
        (3.17,.975,-.96,.89),(3.8,.80,-.81,.805),(4.65,.68,-.60,.675),
        (5.36,.588,-.36,.483),(5.76,.49,-.13,.321),(5.95,.38,.07,.168),(6,.26,.23,.015)]

    def skin(x,t):
        top,bot,r = sample(stations,x)
        v,w = sin(t),cos(t)
        # Throat pleats follow the narrowing mandible.
        throat = ease(-1.1,1.95,x)*ease(5.96,5.08,x)*ease(-.09,-.51,v)
        groove = (.5+.5*cos(t*40))**3 * throat
        bump = .003*sin(5*x+13*t)*sin(11*x-6*t)-.017*groove
        height = (top+bot)*.5+(top-bot)*.5*v
        return (x,height+v*bump,w*(r+bump)),groove

    def hull(u,t):
        x = -5.18+11.18*(.5-.5*cos(u*pi))
        pt,groove = skin(x,t)
        _,y,z = pt
        v = sin(t)
        fleck = sin(17*x+12*t)*sin(9*x-21*t)
        marbling = sin(4*x-7*t)*sin(5*x+4*t)+.64*fleck+.41*sin(31*x+39*t)
        edge = -.46-.17*sin(.96*x)+.12*marbling+.16*ease(.1,2.1,x)
        c = mix(dark,flank,.19+.72*ease(.96,-.45,v)+.068*marbling)
        c = mix(c,silver,ease(edge+.11,edge-.28,v)*ease(-4.42,-.8,x))
        c = mix(c,slate,ease(.68,.99,fleck)*.54)
        return pt,scale(c,(1-.46*groove)*(1+.065*marbling))
    m.surface(108,120,hull)

    # The dorsal hump and hooked fin.
    m.sail([(.63,-3.02,-1.68,.125),(.84,-2.62,-1.83,.14),
            (1,-2.64,-2.12,.09),(1.16,-2.74,-2.47,.05),(1.215,-2.825,-2.79,.009)],dark)
    for s in (-1,1):
        def fluke(u,t):
            z = .012+u*2.15
            a,b,y,r = sample([(0,-5.27,-4.41,.03,.175),(.32,-5.66,-4.51,.02,.14),
                              (1.12,-5.78,-4.77,.035,.108),(1.84,-5.95,-5.37,.19,.055),
                              (2.162,-6,-5.991,.328,.006)],z)
            f = .5+.5*cos(t)
            x = a+(b-a)*f+.028*sin(34*z)*(1-f)*sin(pi*u)
            c = mix(dark,silver,ease(-.25,-.65,sin(t))*ease(.08,.38,f+.105*sin(24*u)))
            return (x,y+r*sin(t)+.037*sin(pi*f),s*z),c
        m.surface(36,16,fluke,s>0)

        def flipper(u,t):
            a,b,y,r = sample([(0,1.05,2.11,-.26,.21),(.16,.76,1.89,-.455,.172),
                              (.43,.11,1.17,-.94,.127),(.7,-.59,.18,-1.35,.098),
                              (.92,-1.28,-.89,-1.56,.063),(1,-1.48,-1.456,-1.525,.009)],u)
            f = .5+.5*cos(t)
            lobe = (.5+.5*cos(57*u))**2
            x = a+(b-a)*f + (.086*lobe*f-.028*sin(77*u)*(1-f))*sin(pi*u)
            z = .62+u*2.68+.17*sin(pi*u)
            c = mix(flank,silver,ease(.14,.37,u+.07*sin(8*t)+.20*ease(.74,1,f)))
            c = mix(c,dark,ease(.76,1,f)*(.5+.5*cos(45*u))*.85)
            return (x,y+r*sin(t)+.097*(f-.5),s*z),c
        m.surface(68,16,flipper,s>0)

        def near(x,t):
            (px,py,pz),_ = skin(x,t)
            return px,py,s*pz

        # Lip line, tapered at both ends, meeting at the tip of the snout.
        jaw = []
        for i in range(49):
            u = i/48
            x = 2.48+3.515*sin(.5*pi*u)
            a = -.02+.275*sin(pi*u)+.103*u
            jaw.append(near(x,a))
        m.thread(jaw,lambda u:.008+.026*sin(pi*u)**.52,ink,8)
        m.thread([(x,y-.047,z) for x,y,z in jaw],lambda u:.003+.027*sin(pi*u),slate)
        x,y,z = near(2.42,-.106)
        m.bead((x,y,z),(.172,.096,.043),dark,16)
        m.bead((x+.005,y,z+s*.028),(.099,.06,.044),ink,16)
        m.bead((x+.016,y,z+s*.064),(.047,.045,.013),tint(0xa48655),12)
        m.bead((x+.02,y,z+s*.075),(.032,.032,.009),ink,12)
        m.bead((x+.038,y+.016,z+s*.082),(.009,.009,.005),white,8)
        for j in range(12):
            u = j/12
            x = 3.32+u*2.74
            a = .62+.08*sin(j*4)+.083*sin(u*3)
            r = .044+.022*(.5+.5*cos(5*j))
            m.bead(near(x,a),(1.48*r,.95*r,r),flank,8)
            if j%3==0:
                x,y,z = near(x,a)
                m.bead((x,y+.57*r,z+s*.76*r),(.021,.017,.024),silver,6)
        m.bead(near(3.13,1.44),(.26,.061,.125),flank,12)
        m.bead(near(3.125,1.42),(.18,.072,.054),ink,12)
    for j in range(9):
        x = 3.65+.257*j
        p,_ = skin(x,pi/2)
        m.bead(p,(.118,.051,.072),flank,10)
    m.write("whale")


def manta():
    m = Mesh()
    dark = tint(0x132339)
    azure = tint(0x3c617b)
    # Continuous dorsal surface across both wings and the central disc.
    rows = [(0,-1.03,1,.024,.314),(.29,-.92,.995,.021,.284),(.58,-.622,.95,.014,.186),
            (1,-.421,.75,-.017,.115),(1.72,-.296,.33,.041,.067),
            (2.24,-.26,-.026,.24,.036),(2.5,-.233,-.219,.415,.004)]

    def wing(u,t):
        z = 2.5*sin((u-.5)*pi)
        w = abs(z)
        a,b,y,r = sample(rows,w)
        f = .5+.5*cos(t)
        x = a+(b-a)*f
        p = x,y+r*sin(t)+.064*sin(pi*f),z
        mark = ease(.165,.033,abs(x-.68+.57*w+.112*sin(w*5)))*ease(.11,.35,w)*ease(1.72,.59,w)
        c = mix(dark,azure,.48+.27*cos(9*x+2*w)+.15*cos(9*w))
        c = mix(c,silver,mark)
        speck = ease(.76,.94,sin(21*z+5*x)*sin(15*x-3*z))*ease(1,.48,w)
        c = mix(c,scale(silver,1-.78*speck),ease(-.02,-.58,sin(t)))
        return p,c
    m.surface(64,36,wing,True)
    m.thread([(-.81-2.04*i/32,.076-.22*sin(pi*i/32),.127*sin(6*i/32)) for i in range(33)],
             lambda u:.006+.108*(1-u)**3,dark,8)
    m.sail([(.132,-.956,-.52,.083),(.248,-.91,-.671,.054),(.417,-1.013,-.979,.006)],dark,7,10)
    for s in (-1,1):
        def lobe(u,t):
            z = .44+.107*sin(4*u)-.062*u
            ang = 1.99*u
            c = (.216-.172*u)*cos(t)
            v = (.118-.101*u)*sin(t)
            return (.729+.78*u,-.03-.093*sin(pi*u)+v*cos(ang)+c*sin(ang),
                    s*(z+c*cos(ang)-v*sin(ang))),mix(azure,silver,ease(.17,-.55,sin(t)))
        m.surface(15,12,lobe,s<0)
        m.bead((.872,.037,.571*s),(.12,.115,.091),dark,12)
        m.bead((.891,.053,.636*s),(.073,.073,.048),ink,12)
        m.bead((.908,.078,.678*s),(.018,.021,.008),silver,8)
        for i in range(5):
            gill=[]
            for j in range(10):
                z = .087+.041*j
                x = .592-.122*i-.053*sin(pi*j/9)
                a,b,y,r = sample(rows,z)
                f = (x-a)/(b-a)
                gill.append((x,y-2*r*sqrt(f*(1-f))+.064*sin(pi*f),s*z))
            m.thread(gill,lambda u:.003+.012*sin(pi*u),dark,5)
    m.thread([(1-.031*(i/12)**2,.022,-.36+.03*(i+12)) for i in range(-12,13)],
             lambda u:.006+.021*sin(pi*u),ink,6)
    m.write("ray")


def fish():
    m = Mesh()
    teal = tint(0x147499)
    gold = tint(0xffc33e)
    def flank(u,t):
        v = sin(t)
        r = .009+.065*sin(pi*u)**.76*(.55+.72*u)
        c = mix(silver,teal,ease(-.5,.75,v))
        if abs(v)<.12:
            c = gold
        return (-.213+.513*u,.007*sin(pi*u)+r*v,.58*r*cos(t)),c
    m.surface(12,12,flank)
    for s in (-1,1):
        m.sail([(0,-.243,-.195,.012),(.021,-.251,-.211,.008),
                (.068,-.30,-.296,.002)],gold,4,5,s)
        m.sail([(.051,-.071,.106,.005),(.073,-.044,.076,.004),
                (.113 if s>0 else .084,.015,.02,.001)],teal if s>0 else silver,4,5,s)
        m.bead((.218,.023,s*.030),(.022,.022,.009),ink,8)
        m.bead((.226,.028,s*.038),(.005,.005,.002),white,5)
    m.write("fish")


def jelly():
    m = Mesh()
    mauve = tint(0x884db6)
    ice = tint(0x94f8ff)
    pink = tint(0xffa4ea)
    blue = tint(0x428bdd)
    # Rolled bell margin, radial canals and an underside curving back in.
    def bell(u,t):
        h,r = sample([(0,.698,.008),(.15,.644,.283),(.29,.585,.479),
                      (.383,.62,.516),(.59,.894,.446),(.819,1.072,.19),(1,1.1,.003)],u)
        ripple = cos(16*t)
        r += .009*ripple*ease(.62,.27,u)*ease(.1,.36,u)
        h += .026*ripple*ease(.18,.31,u)*ease(.58,.36,u)
        c = mix(mauve,blue,ease(.29,.69,u))
        c = mix(c,ice,ease(.52,.96,u)*.77)
        c = mix(c,ice,ease(.52,1,ripple)*.66*ease(.94,.59,u))
        c = mix(c,pink,ease(.086,.021,abs(.338-u)))
        return (r*cos(t),h,r*sin(t)),c
    m.surface(26,96,bell)
    for j in range(4):
        phase = tau*j/4
        # Chiffon-like ribbon arms with a glowing ruffled rim.
        def arm(u,t):
            a = phase+5*u+.46*sin(13*u+phase)
            r = .089+.035*sin(11*u+phase)+.062*u
            w = .007+.084*(1-u)**.64*(1+.41*cos(31*u+phase))
            v = .36*w*sin(t)
            d = r+w*cos(t)
            return (d*cos(a)-v*sin(a)+.11*u*u, .717-u*(1.398+.12*cos(phase)),
                    d*sin(a)+v*cos(a)),mix(mauve,pink,.54+.39*cos(t))
        m.surface(38,8,arm)
        loop=[]
        for i in range(33):
            t = i*tau/32
            r = .183+.105*cos(t)
            k = .087*sin(t)
            h = 1.103-.87*(r*r+k*k)
            loop.append((r*cos(phase)-k*sin(phase),h,r*sin(phase)+k*cos(phase)))
        m.thread(loop,.013,pink,6)
    for j in range(16):
        a = tau*j/16
        points = []
        for i in range(32):
            u = i/31
            r = .459-.105*sin(pi*u)+.054*sin(12*u+5*a)*u
            v = .085*u*sin(17*u+3*a)
            points.append((r*cos(a)-v*sin(a)+.151*u*u,.649-u*(1.515+.23*cos(7*a)),r*sin(a)+v*cos(a)))
        m.thread(points,lambda u:.002+.01*(1-u)**.78,lambda u:mix(ice,pink,.5+.48*sin(10*u+a)),5)
    m.write("jelly")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    whale()
    manta()
    fish()
    jelly()
