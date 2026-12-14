"""Foreground coral shelf for Glubina. Blender -Y faces the viewing dome."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from forms import g, R, C, random, sin, cos, pi, tau, linear, tint, Vector

random.seed(27465)
UP = Vector((0,0,1))


def mix(a, b, t):
    return tuple(i*(1-t)+j*t for i,j in zip(linear(a),linear(b)))


def mesh(verts, faces, colors):
    g.add(verts, faces, 'ffffff', True)
    g.geo['base'][2][-len(verts):] = [(*linear(c),1.) for c in colors]


def bands(points, colors, n, closed=True):
    faces=[]
    for j in range(0,len(points)-n,n):
        for i in range(n if closed else n-1):
            a,b=j+i,j+(i+1)%n
            faces.append((a,b,b+n,a+n))
    mesh(points,faces,colors)


def stone(x,y,z,w,d,h,n=12,m=6):
    v,c=[],[]
    u=R(0,tau)
    slope=R(-.12,.12)
    for j in range(m+1):
        t=j/m
        lat=(t-.5)*pi
        h0=sin(lat)
        rad=max(.05,cos(lat)**.59)
        for i in range(n):
            a=tau*i/n+.055*sin(j+u)
            r=rad*(1+.075*sin(a*3+u)+.046*cos(a*7+j*.65)+R(-.064,.064))
            k=h0+.067*rad*sin(a*4+u)+R(-.044,.044)*rad
            v.append((x+w*r*cos(a)+slope*h0,y+d*r*sin(a),max(0,z+h*k)))
            # Dark undercuts, a green algal coating and flecks of coralline algae.
            rgb=mix('071733','295370',t)
            if t>.61:
                rgb=mix(rgb,C(['169188','328490','459c80','507ca9']),R(.38,.9))
            if j and j<m and R(0,1)<.07:
                rgb=mix(rgb,'a0378a',.36)
            c.append(tint(rgb,R(.66,1.22)))
    bands(v,c,n)
    mesh(v[-n:],[tuple(range(n))],c[-n:])


def stem(p,q,r,s,a,b,n=5):
    p,q=Vector(p),Vector(q)
    t=(q-p).normalized()
    u=t.cross(Vector((0,1,0))).normalized()
    w=t.cross(u)
    v=[ctr+rad*(cos(tau*i/n)*u+sin(tau*i/n)*w)
       for ctr,rad in ((p,r),(q,s)) for i in range(n)]
    bands(v,[a]*n+[b]*n,n)


def fan(x,y,z,scale,palette,lean=0,levels=4):
    """A broad gorgonian. Unequal branches and growth planes break symmetry."""
    origin=Vector((x,y,z))
    def branch(p,az,length,r,level):
        a=az+R(-.15,.15)
        d=Vector((sin(a),R(-.19,.18),cos(a)))
        q=p+d*length
        a0=level/(levels+1)
        a1=(level+1)/(levels+1)
        ca=mix(palette[0],palette[1],a0*a0)
        cb=mix(palette[0],palette[1],a1*a1)
        stem(p-d*r*.7,q+d*r*.3,r,r*.79,ca,cb)
        if level==levels:
            stem(q,q+d*length*.39,r*.94,.001,cb,palette[2])
            return
        for sign in (-1,1):
            bend=R(.30,.73)
            branch(q,a*.79+sign*bend,length*R(.69,.86),r*R(.65,.77),level+1)
        if level in (1,2) and R(0,1)<.5:
            branch(p.lerp(q,.47),a*.85+R(-.1,.1),length*.52,r*.52,level+1)
    branch(origin,lean,.343*scale,.06*scale,0)
    for sign in (-1,1):
        branch(origin+UP*.068*scale,lean+sign*.99,.282*scale,.038*scale,1)


def sponges(x,y,z,s,palette,n=8):
    # Hollow, flared mouths with a lip and dark recessed inner lining.
    for i in range(n):
        a=i*2.4
        k=(i/n)**.5
        r=s*R(.062,.112)
        h=s*R(.38,.81)*(1-k*.19)
        t=Vector((k*cos(a),k*sin(a),0))
        p=Vector((x,y,z-.09*s))+t*.162*s
        p.y=surface(p.x,p.z,y)+.036
        v,c=[],[]
        for f,width,col in ((0,.84,palette[0]),(.57,.98,palette[1]),(.88,.9,palette[1]),
                            (1,1,palette[2]),(1.02,.71,palette[2]),(.88,.59,palette[0]),(.75,.06,'100c35')):
            for j in range(10):
                u=tau*j/10
                vec=Vector((cos(u),sin(u),0))
                v.append(p+t*(f*f*.27*s)+vec*r*width+UP*(f*h-r*.42*vec.dot(t)*f)
                         -Vector((0,.115*f*s,0)))
                c.append(tint(col,.81+.18*cos(3*u+i)))
        bands(v,c,10)


def kelp(x,y,z,h,spread,n):
    for i in range(n):
        height=R(.55,1.1)*h
        w=R(.048,.101)*h
        angle=R(0,tau)
        lean=R(-spread,spread)
        tip=C(['a8f684','38d9bc','a4e162','68dffa'])
        v,c=[],[]
        for j in range(9):
            f=j/8
            dx=f*lean+.079*h*(sin(7*f+angle)-sin(angle))
            rad=w*(.04+sin(pi*f)**.65)
            ctr=Vector((x+dx,y+.19*h*f*cos(angle),z+height*f))
            for k in (-1,0,1):
                v.append(ctr+Vector((k*rad,rad*(.45*k*sin(f*6+angle)-.57*(k==0)),0)))
                c.append(tint(mix('004e60',tip,f*f),1 if k==0 else .65))
        bands(v,c,3,False)


def plates(x,y,z,s,palette):
    # Shelves are irregular fluted crescents. Their undersides remain in shadow.
    for j in range(4):
        k=s*R(.74,1.05)*(1-j*.079)
        v,c=[],[]
        for radius,height,color in ((.1,-.17,palette[0]),(.68,-.036,palette[1]),
                                     (.95,.112,palette[1]),(1,.152,palette[2]),(1,.077,palette[1]),
                                     (.34,-.18,palette[0])):
            for i in range(19):
                a=1.87-i*3.74/18
                r=k*radius*(1+.053*sin(5*a+j)+.081*cos(3*a-j))
                v.append((x+r*sin(a)+s*.2*cos(3*j),y-.86*r*cos(a),
                          z+j*s*.34+k*height+.061*r*sin(5*a+j)+.165*r*sin(a+j*.42)))
                c.append(tint(color,.87+.13*cos(3*a-j)))
        bands(v,c,19,False)


def star(x,y,z,r,phase):
    y=surface(x,z,y)-.025
    v=[(x,y-r*.43,z)]
    c=['ffbb42']
    for i in range(10):
        a=phase+tau*i/10
        w=r*(.43 if i%2 else 1)
        xx,zz=x+w*cos(a),z+w*sin(a)
        v.append((xx,min(y,surface(xx,zz,y)-.018),zz))
        c.append('ff613b' if i%2 else 'ffcd5a')
    mesh(v,[(0,i+1,1+(i+1)%10) for i in range(10)],c)


def surface(x,z,fallback):
    # Attach the foreground colonies to the nearest facet in a -Y projection.
    depth=fallback
    for (a,b,c) in facets:
        u,v=b[0]-a[0],b[2]-a[2]
        w,t=c[0]-a[0],c[2]-a[2]
        d=u*t-v*w
        if abs(d)<1.e-7: continue
        m=((x-a[0])*t-(z-a[2])*w)/d
        n=((z-a[2])*u-(x-a[0])*v)/d
        if m>=0 and n>=0 and m+n<=1:
            depth=min(depth,a[1]+m*(b[1]-a[1])+n*(c[1]-a[1]))
    return depth


def hydroids(x,z,w,h,colors,count):
    for i in range(count):
        a=i*2.4
        f=(i/count)**.5
        u=x+w*f*cos(a)
        t=z+h*f*sin(a)
        y=surface(u,t,1.)
        if y>0:continue
        r=R(.014,.032)
        root=Vector((u,y+.02,t))
        end=Vector((u+.067*f*cos(a),y-.059,t+R(.054,.112)))
        stem(root,end,r*.76,r*.6,colors[0],colors[1],4)
        q=end+(end-root).normalized()*r
        stem(end,q,r*.6,r,colors[1],colors[2],4)
        stem(q,q+(end-root).normalized()*r,r,.001,colors[2],colors[2],4)


stone(-.22,.06,.27,1.58,.74,.36,18)
stone(-1.152,.136,1.23,.709,.731,1.31,18,10)
stone(-.293,.085,.781,.764,.671,.905,16,8)
stone(-1.236,-.386,.553,.639,.394,.682)
stone(.584,.079,.379,.633,.606,.493)
stone(1.383,.035,.23,.452,.458,.27)
stone(-.283,-.517,.329,.557,.311,.385)
for j in range(13):
    r=R(.105,.219)
    stone(-1.59+.266*j,R(-.755,-.568),r*.57,r,r*.77,r,8,4)

v,faces,_,_=g.geo['base']
facets=[(v[f[0]],v[f[i]],v[f[i+1]]) for f in faces for i in range(1,len(f)-1)]

kelp(-1.372,.32,2.13,1.621,.409,8)
kelp(-.61,.388,1.42,1.49,.405,7)
kelp(.421,.243,.688,1.345,.353,8)
kelp(1.393,.138,.316,.569,.294,6)
kelp(-.875,-.57,.685,.915,.28,6)
kelp(.117,-.622,.215,.425,.228,5)
kelp(1.207,-.467,.161,.352,.22,6)

fan(-1.033,-.074,2.347,1.197,('911457','ff625e','ffdef0'),.066)
fan(-.014,-.142,1.287,1.036,('48267b','e754d3','ffbced'),.168)
fan(.983,-.088,.539,.803,('c13b34','ffb83d','fff8a5'),.274,3)
fan(-.47,-.594,.559,.679,('511759','f74375','ffe9bf'),-.112,3)

sponges(-1.319,-.476,1.64,.961,('b02927','ff9c2c','ffe591'))
sponges(.467,-.385,.598,.833,('6b256f','cf62de','feafeb'))
sponges(-1.397,-.738,.214,.478,('094991','1ea6d7','72f6ff'),5)
sponges(1.495,-.294,.308,.59,('882b21','ff8c39','fff79c'),5)
plates(-1.357,-.526,1.185,.41,('822a50','ff6443','ffd6ad'))
plates(-.662,-.33,1.67,.407,('124282','43c8ee','cffff6'))
plates(.034,-.502,.803,.351,('923252','fa804d','ffe6ba'))
plates(.745,-.43,.297,.272,('0e458c','68c6ff','87f5ed'))
star(-1.061,-.834,.746,.177,.395)
star(-.367,-.89,.364,.127,.123)
star(1.109,-.503,.269,.106,.862)
hydroids(-.943,2.104,.213,.098,('28818a','83f9ce','d5ff94'),33)
hydroids(-.204,1.324,.265,.123,('390b80','ab58ed','ffb0dd'),42)
hydroids(-1.505,.815,.18,.118,('46168a','956aff','e8aeff'),35)
hydroids(-.783,.346,.161,.078,('f25061','ff876f','ffed9d'),24)
hydroids(.805,.589,.121,.078,('7d359a','f968aa','ffe5ae'),24)
hydroids(.002,.515,.102,.056,('32898d','4ddbd3','b7ffea'),17)

vertices,faces,colors,_=g.geo['base']
vertices[:]=[(x,y*.931,z) for x,y,z in vertices]
triangles=sum(len(f)-2 for f in faces)
print('Reef triangles',triangles,'bounds',[(min(axis),max(axis)) for axis in zip(*vertices)])
assert triangles<=20000 and len(vertices)==len(colors)
g.flush('dive_reef')
