"""Small-batch parcel graphics and corrugated cartons for the playable garages."""
from math import cos,sin
import random

import bpy
import numpy as np
from mathutils import Vector
from houses_mesh import X,Y,Z,face,box,colour,WALL,METAL

ATLAS=8
N=256
DIGITS=('75557','26227','71747','71717','55711','74717','74757','71111','75757','75717')
PALETTE=('b98a59','ceab7c','9e7047','d2c8a9')
INK='312d29'
PAPER='f1eee0'


def rgb(code):
    return np.array(tuple(bytes.fromhex(code)),dtype=np.float32)


def tile(stock,variant,gen):
    # Draw directly at atlas resolution. All coordinates here run from top left.
    n=N
    y,x=np.mgrid[0:n,0:n]
    base=rgb(PALETTE[stock])
    data=np.broadcast_to(base,(n,n,3)).copy()

    def rect(a,b,w,h,c,alpha=1.):
        region=data[b:b+h,a:a+w]
        region[:]=region*(1-alpha)+rgb(c)*alpha

    def text(a,b,s,k=2,c=INK):
        for j,ch in enumerate(s):
            for r,mask in enumerate(DIGITS[int(ch)]):
                for i in range(3):
                    if int(mask)&(4>>i):rect(a+(4*j+i)*k,b+r*k,k,k,c)

    def barcode(a,b,w,h):
        end=a+w
        for i in range(48):
            size=int(gen.choice((1,1,1,2,2,3)))
            rect(a,b,size,h-int(gen.integers(0,3)),INK)
            a+=size+int(gen.choice((1,1,2,3)))
            if a>=end:break

    def sticker(a,b,number):
        # Warm paper, adhesive offset, torn corner, a route band and barcode.
        rect(a+2,b+2,91,67,'544938',.42)
        rect(a,b,92,67,PAPER)
        hue=('27616b','9e4228','bc7722','456454')[stock]
        rect(a+3,b+3,86,13,hue)
        text(a+7,b+5,number,2,'fffcf0')
        rect(a+71,b+4,12,10,'fffeef')
        for k,w in enumerate((47,38,44)):
            rect(a+6,b+20+k*4,w,2,'77746d')
        rect(a+62,b+20,21,11,'cfc9ba')
        barcode(a+6,b+35,78,19)
        text(a+7,b+58,number+'0473',1)
        for k in range(7):
            rect(a+85+k,b+66-k,7-k,1,'cfc7ab')

    def this_side(a,b,scale=1):
        for j in (0,15):
            rect(a+j*scale,b+6*scale,5*scale,17*scale,INK,.79)
            for k in range(9):rect(a+(j+2-k)*scale,b+k*scale,(2*k+1)*scale,scale,INK,.84)
        rect(a-3*scale,b+25*scale,26*scale,3*scale,INK,.85)

    def tape(a,b,w,h):
        rect(a-1,b,w+2,h,'5b3e22',.47)
        rect(a,b,w,h,'e8ac53' if stock!=3 else '9c6f4a',.67)
        rect(a+3,b,3,h,'ffedc8',.39)
        rect(a+w-4,b,1,h,'fff9d8',.57)
        for k in range(4):
            q=int(gen.integers(4,max(5,h-3)))
            rect(a+2,b+q,w-4,1,'ffecd6',.22)
        for k in range(0,w,3):
            rect(a+k,b+h,2,2,'d59852',.67)

    # Dry fibre, compressed edges and a few diagonal handling creases.
    seam=np.minimum.reduce((x,n-1-x,y,n-1-y))
    data*= (1.-.24*np.exp(-seam/5.))[...,None]
    data+=(1.2*np.sin(x*1.35)+1.4*np.sin(y*.62))[...,None]
    for j in range(3):
        trace=(x*gen.uniform(.26,.65)+y-gen.uniform(20,250))
        if j==1:trace=np.flip(trace,axis=1)
        data+=((6*np.exp(-((trace-.6)/1.9)**2)-11*np.exp(-((trace+1.6)/1.4)**2))*
               np.exp(-np.minimum(x,n-1-x)/27.))[...,None]
    num=str(100+stock*19+variant*7)
    if variant==3:
        # Closure seam across the top. The strip runs over both end faces.
        rect(0,125,n,5,INK,.69)
        rect(0,110,n,34,'cc8535',.47)
        rect(0,114,n,2,'fff0cb',.35)
        for i in (15,235):
            rect(i,1,2,n-2,INK,.18)
        if stock%2:sticker(38,23,num)
        else:
            text(32,26,num,4,'5f493e')
            barcode(34,53,75,17)
    elif variant==2:
        tape(108,0,39,68)
        tape(108,215,39,41)
        rect(0,231,n,2,INK,.29)
        this_side(40,127,2)
        text(122,126,num,6)
        barcode(126,165,68,16)
    elif variant==1:
        rect(0,16,n,2,INK,.31)
        rect(0,230,n,2,INK,.31)
        sticker(129,99,num)
        this_side(43,75,2)
        text(32,157,num,3)
        if stock%2:
            rect(0,203,n,13,'335963' if stock==1 else 'a74226',.86)
            rect(0,222,n,3,INK,.47)
        else:
            tape(176,0,35,46)
            tape(176,218,35,38)
    else:
        tape(111,0,32,55)
        tape(111,213,32,43)
        sticker(27,71,num)
        text(162,122,num,5)
        for i in range(4):
            rect(164,156+5*i,(54,40,47,51)[i],2,INK,.58)
        if stock%2:this_side(188,49)
        else:
            rect(147,50,73,36,'9b3d27',.93)
            this_side(175,54)
        rect(18,193,93,3,INK,.54)
        rect(18,199,61,2,INK,.46)
    data+=gen.normal(0,3.8,(n,n,1))
    # Duplicate a few border pixels as a gutter for filtered lookups.
    data[:3]=data[3]
    data[-3:]=data[-4]
    data[:,:3]=data[:,3:4]
    data[:,-3:]=data[:,-4:-3]
    return np.clip(data,0,255).astype(np.uint8)


def material():
    gen=np.random.default_rng(44701)
    image=bpy.data.images.new('Cedar Heights | package print',N*4,N*4,alpha=False)
    pixels=np.ones((4*N,4*N,4),dtype=np.float32)
    for row in range(4):
        for col in range(4):
            ink=tile(row,col,gen)[::-1].astype(np.float32)/255
            pixels[row*N:(row+1)*N,col*N:(col+1)*N,:3]=np.where(
                ink<.04045,ink/12.92,((ink+.055)/1.055)**2.4)
    image.pixels.foreach_set(pixels.ravel())
    image.file_format='JPEG'
    image.pack()
    m=bpy.data.materials.new('Kraft paper and printing')
    m.use_nodes=True
    m.use_backface_culling=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.84
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=image
    m.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    return m


def carton(x,y,bottom,w,d,h,side,kind,variant,r):
    # Front and back long faces, two folded ends, narrow chamfers and a taped lid.
    base=Vector((x,y,bottom))
    ang=r.uniform(-.041,.041)
    a=Vector((cos(ang),sin(ang),0))*side
    b=Vector((-sin(ang),cos(ang),0))*side
    u,v=w*.5,d*.5
    k=.008
    perimeter=[(-u+k,-v),(u-k,-v),(u,-v+k),(u,v-k),
               (u-k,v),(-u+k,v),(-u,v-k),(-u,-v+k)]
    low=[base+a*i+b*j for i,j in perimeter]
    high=[p+Z*(h-.006) for p in low]
    def coord(tx,ty,index):
        return ((index+.017+.966*tx)*.25,(kind+.017+.966*ty)*.25)
    tint=colour('fff9ed',r.uniform(.82,1.0))
    for i in range(8):
        j=(i+1)%8
        tile_id=variant if i in (0,4) else 2
        t=.023 if i%2 else 1.
        uv=[coord(s,z,tile_id) for s,z in [(0,0),(t,0),(t,1),(0,1)]]
        face([low[i],low[j],high[j],high[i]],tint,ATLAS,uv,[.66,.68,1.,1.])
    face(low[::-1],PALETTE[kind])
    # Each flap has a lip, and the tape crosses the join.
    cap=[p+Z*.006 for p in high]
    for i in range(8):
        j=(i+1)%8
        face([high[i],high[j],cap[j],cap[i]],colour(PALETTE[kind],.67))
    face(cap,tint,ATLAS,[coord(i/w+.5,j/d+.5,3) for i,j in perimeter])
    if variant==1 and kind%2==0:
        q=base+Z*(h-.034)
        box(*q,w+.004,d+.006,.059,colour(PALETTE[kind],.88),b=.005,axes=(a,b,Z))


def tote(x,y,z,w,d,h,c):
    box(x,y,z+h*.5,w-.02,d-.025,h-.018,c,b=.021)
    box(x,y,z+h-.034,w,d,.065,'b6b5a9',b=.008)
    for v in (-1,1):
        box(x,y+v*(d*.5-.007),z+h*.617,.138,.022,.066,'24323a',b=.008)
        box(x,y+v*(d*.5-.018),z+h*.235,w*.453,.021,.063,'b9b4a1')
    for s in (-1,1):
        box(x+s*w*.488,y,z+h*.432,.027,d*.77,h*.653,c,b=.005)
        box(x+s*w*.491,y,z+h*.676,.035,.126,.055,'20272c',b=.008)


def deep_shelf(x,z,row,pair,style):
    r=random.Random(277+row+17*style+pair*54)
    height=(.374,.433,.28,.462,.33,.417,.352,.397)
    for k in range(2):
        j=(row*4+pair*2+k+style*7)%16
        cx=x+(k-.5)*.57+r.uniform(-.014,.014)
        w=r.uniform(.458,.525)
        d=r.uniform(.381,.437)
        y=-5.062+r.uniform(-.015,.007)
        if j in (3,12):
            tote(cx,y,z,w,d,.345,'416072' if j==3 else '7b8068')
        elif j in (5,10):
            carton(cx,y,z,w,d,.193,1,j%3,1,r)
            carton(cx-.013,y,z+.194,w*.87,d*.92,.215,1,3,0,r)
        else:
            carton(cx,y,z,w,d,height[j%8],1,(j*3+row)%4,(j//2)%2,r)


def shallow_shelf(x,z,i,j,style):
    r=random.Random(723+i*7+j+style*64)
    h=r.uniform(.248,.44)
    w=r.uniform(.382,.448)
    d=r.uniform(.338,.373)
    y=-1.309+r.uniform(0.,.012)
    kind=(i*3+j+style)%4
    if (i+j*3+style)%7==1:
        tote(x,y,z,w,d,.337,'566c72')
    else:
        carton(x,y,z,w,d,h,-1,kind,(i+j+style)%2,r)
