"""Painted Pacific hillside blocks. One opaque atlas shared by all villas."""
import random
from math import sin, cos, pi
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy
import numpy as np
import forms as F

# 2x4 atlas: six elevations, a shingle swatch and a masonry swatch.
N=512
GUTTER=6
def rgb(code):
    return np.array(tuple(bytes.fromhex(code)),dtype=np.float32)/255.

def tile(index):
    rng=np.random.default_rng(4130+index)
    y,x=np.mgrid[0:N,0:N].astype('f')
    u=x/N;v=y/N
    rgbm=np.zeros((N,N,3),dtype='f')
    def fill(mask,code,k=1.):
        color=rgb(code) if isinstance(code,str) else np.array(code)
        if np.isscalar(k):rgbm[mask]=color*k
        else:rgbm[mask]=color*k[mask,None]
    def rect(cx,cy,w,h,c,k=1.):
        fill((abs(x-cx)<w*.5)&(abs(y-cy)<h*.5),c,k)
    def soft(size):
        field=rng.normal(size=(size,size))
        a=np.clip(u*size,0,size-.001);b=np.clip(v*size,0,size-.001)
        i=a.astype(int);j=b.astype(int);r=a-i;s=b-j
        q=(i+1)%size;p=(j+1)%size
        return (field[j,i]*(1-r)+field[j,q]*r)*(1-s)+(field[p,i]*(1-r)+field[p,q]*r)*s
    broad=soft(8);fine=soft(49)
    if index==6:
        # Rounded terra-cotta pans, dark edges and staggered overlap.
        row=(v*19).astype(int)
        phase=u*40+.29*(row%2)
        tone=.70+.21*np.sin(np.pi*(phase%1))**1.65
        tone*=1.-.41*((v*19)%1)**8
        tone*=np.where(phase%1<.072,.51,1.)
        tone*=rng.uniform(.83,1.07,(19,40))[row,phase.astype(int)%40]
        rgbm[:]=tone[:,:,None]
    elif index==7:
        row=(v*15).astype(int);phase=u*8+.5*(row%2)
        value=rng.uniform(.64,.90,(15,8))[row,phase.astype(int)%8]
        value*=1.-.26*((phase%1<.022)|(v*15%1<.048))
        value+=.074*(v*15%1>.939)
        rgbm[:]=value[:,:,None]
    else:
        body=rgb(['e1ba86','83a5ae','e6d4ba','be7b62','859c92','b8a484'][index])
        trim=rgb(['fff1d2','f7eeda','faf1df','ffe5c7','eee4cc','f1e4ce'][index])
        accent=rgb(['446773','374e64','526a5c','67423d','375753','6d5f55'][index])
        shade=rgb('4e4143')
        rgbm[:]=body
        if index in (1,3,4):
            lap=(v*36)%1
            rgbm*=np.where(lap<.15,.74,.96+.065*lap)[:,:,None]
        # Soft contact directly below the eaves and behind the trim.
        rgbm*=np.minimum(1.,.51+6.6*(1.-v))[:,:,None]
        rgbm*=np.minimum(1.,.76+1.6*v)[:,:,None]
        rect(256,22,512,44,'877d70')
        rect(256,43,512,10,trim,.84)
        rect(256,485,512,12,shade,.93)
        rect(256,495,512,15,trim,.93)
        for cx in (7,505):
            rect(cx,260,14,444,trim,.90)
        if index in (0,1,3):
            rect(256,239,512,7,shade,.82)
            rect(256,247,512,11,trim,.93)
        def window(a,b,w,h,shutters=False):
            rect(a+6,b-7,w+17,h+20,body,.56)
            rect(a,b,w+13,h+15,trim,.91)
            rect(a,b,w+1,h+1,'253440')
            inside=(abs(x-a)<w*.5-3)&(abs(y-b)<h*.5-4)
            depth=rng.uniform(.7,1.14)
            fill(inside,'5881a0',(.59+.47*(y-b)/h+.095*broad)*depth)
            reflection=inside&((x+y*1.25+index*33)%87<31)
            fill(reflection,'a2c3d6',(.51+.30*(y-b)/h)*depth)
            fill(inside&(y>b+h*.19),'a6b1a9',.64+.16*((y%6)<3))
            if rng.random()<.57:
                fill(inside&(abs(x-a)>w*(.35+.047*np.sin(y*.055))),'eee5c6',.55+.05*np.sin(x*.48))
            rect(a,b,5,h,trim)
            rect(a,b-2,w,6,trim)
            rect(a,b-h*.5-6,w+23,9,trim)
            if shutters:
                for s in (-1,1):
                    xx=a+s*(w*.5+22)
                    rect(xx,b-3,26,h+6,shade,.84)
                    rect(xx,b,25,h+5,accent)
                    rect(xx,b,19,h-9,accent,.71+.34*(y%7>4))
        for cx in (86,256,426):
            window(cx,367,88 if index%2 else 79,112,(index%3)!=1)
            if index%3==1:
                rect(cx,440,120,8,trim)
                rect(cx,451,101,6,trim,.88)
        if index in (1,2,5):
            rect(179,122,301,174,trim)
            rect(179,121,284,161,'423f40')
            for j in range(5):
                rect(179,62+30*j,271,28,accent,.83+.037*j)
                for k in range(5):
                    rect(74+52*k,62+30*j,46,19,accent if j<4 else '283e4e',1.14)
            door=420
        else:
            window(86,146,75,92,True)
            window(426,146,75,92,True)
            door=256
        rect(door,117,99,172,trim)
        rect(door,114,84,165,accent,.52)
        rect(door,113,74,158,accent)
        rect(door,150,55,59,'273f4d')
        rect(door,150,4,59,trim)
        rect(door,150,55,4,trim)
        for shift in (-15,15):rect(door+shift,77,23,53,accent,.74)
        rect(door+27,98,5,7,'e5b97e')
        rect(door,31,116,8,trim,.78)
        rect(door,21,130,9,trim,.58)
        rect(door,10,148,10,trim,.43)
        rect(door,209,127,13,trim)
        rect(door,220,132,9,accent)
    grain=.024 if index<6 else .053
    rgbm*=1.+grain*(rng.normal(size=x.shape)+.56*broad+.73*fine)[:,:,None]
    # Extend the border to avoid colour bleed into neighbouring islands.
    idx=np.clip(np.arange(N),GUTTER,N-1-GUTTER)
    return np.clip(rgbm[idx[:,None],idx[None,:]],0,1)


def atlas_material():
    n=N
    pix=np.ones((2*n,4*n,4),dtype='f')
    for i in range(8):
        r=i//4*n;c=i%4*n
        pix[r:r+n,c:c+n,:3]=tile(i)
    img=bpy.data.images.new('Vista elevations',4*n,2*n,alpha=False)
    img.pixels.foreach_set(pix.ravel())
    img.pack()
    m=bpy.data.materials.new('Vista elevations')
    m.use_backface_culling=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.79
    texture=m.node_tree.nodes.new('ShaderNodeTexImage')
    texture.image=img
    m.node_tree.links.new(texture.outputs['Color'],p.inputs['Base Color'])
    return m


class Facades:
    def __init__(self):
        self.pos=[];self.uv=[];self.faces=[];self.color=[]

    def panel(self,vs,which,code='ffffff',scale=1.,uv=None):
        k=len(self.pos);self.pos.extend(vs)
        self.faces.append(tuple(k+i for i in range(len(vs))))
        if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)]
        pad=(GUTTER+1)/N
        for a,b in uv:
            self.uv.append(((which%4+pad+a*(1.-2*pad))/4,(which//4+pad+b*(1.-2*pad))/2))
        self.color.extend([(*F.tint(code,scale),1.)]*len(vs))

    def build(self):
        me=bpy.data.meshes.new('Vista terraces')
        me.from_pydata(self.pos,[],self.faces);me.update()
        uv=me.uv_layers.new(name='Elevation')
        for c in me.loops:uv.data[c.index].uv=self.uv[c.vertex_index]
        attrs=me.color_attributes.new(name='Col',domain='POINT',type='BYTE_COLOR')
        attrs.data.foreach_set('color',[q for row in self.color for q in row])
        ob=bpy.data.objects.new('Vista terraces',me)
        bpy.context.collection.objects.link(ob)
        me.materials.append(atlas_material())


def export_coast(lots):
    mesh=Facades()
    rng=random.Random(5756)
    # Additional setback rows hide the open edge of the hill seen through
    # gaps in the cross street. Stay well outside all playable house plots.
    infill=[]
    setback=random.Random(8551)
    for side in (-1,1):
        for i in range(6):
            for j in range(4):
                x=side*(37+i*13+setback.uniform(-.7,.7))
                y=-36+13*j+setback.uniform(-.55,.55)
                infill.append((side,3,j,x,y,0.,setback.uniform(9.,11.4),setback.uniform(9.,11.),setback.randrange(6),setback.randrange(6)))
    for side,row,j,x,y,z,w,l,style,roof in lots+infill:
        # The coast node is vertically compressed and offset in the live scene.
        ground=lambda s:(-.125*(min(25.,s)+max(0.,s-35.))+1.64)/.91
        land=ground(y)
        lower=land-(.62 if row==0 else .96)
        h=rng.uniform(6.7,7.52)
        if row>1:lower=max(lower,z-h)
        if row==0:x=(14.45+w*.5+rng.uniform(.15,1.4))*side
        e=lower+h
        a=w/2;b=l/2
        corners=[(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
        tint=rng.uniform(.74,.97)
        for i in range(4):
            px,py=corners[i];qx,qy=corners[(i+1)%4]
            mesh.panel([(px,py,lower),(qx,qy,lower),(qx,qy,e),(px,py,e)],style,scale=tint)
            if row>1 or row==0:
                mesh.panel([(px,py,land-5),(qx,qy,land-5),(qx,qy,lower),(px,py,lower)],7,'918579')
        # Slate courses, shadow fascia, projecting eaves and cream gable end.
        roof_color=['ce7550','ba7851','667180','a95c44','71717b','914b37'][roof]
        rise=rng.uniform(1.48,2.50)
        a+=.34;b+=.37
        P=(x-a,y-b,e);Q=(x+a,y-b,e);R=(x+a,y+b,e);S=(x-a,y+b,e)
        A=(x,y-b,e+rise);B=(x,y+b,e+rise)
        mesh.panel([S,P,A,B],6,roof_color)
        mesh.panel([Q,R,B,A],6,roof_color)
        mesh.panel([P,Q,A],7,'e2d5bf',uv=[(0,0),(1,0),(.5,.31)])
        mesh.panel([R,S,B],7,'e2d5bf',uv=[(0,0),(1,0),(.5,.31)])
        F.box(x,y,e-.065,w+.56,l+.64,.188,'d4c6ae')
        if row>2:continue
        F.box(x,y,e+rise,.216,l+.78,.20,roof_color)
        F.box(x,y,e-.215,w+.16,l+.23,.123,'745b4e')
        F.box(x+w*.25,y+l*.23,e+rise*.54,.76,.78,rise+.56,'ddd1b9')
        F.box(x+w*.25,y+l*.23,e+rise*1.04+.26,.91,.94,.18,'827169')
        F.box(x,y-b-.023,e+.55,1.31,.11,.44,'e7dacb')
        for k in range(3):F.box(x,y-b-.091,e+.405+k*.135,1.14,.085,.081,'56606a')
        if row:continue
        wall=x-side*(w*.5)
        # Recessed entries, projecting window ledges and striped gallery rails.
        for line in [-.336,0,.336]:
            center=y+line*l
            F.box(wall-side*.14,center,lower+.593*h,.32,l*.227,.126,'d4c4a8')
            F.box(wall-side*.112,center,lower+.86*h,.247,l*.213,.105,'f0e2c6')
        if j%3!=1:
            F.box(wall-side*.54,y,lower+.482*h,1.14,l*.851,.178,'ded5c5')
            F.box(wall-side*1.065,y,lower+.482*h+1.02,.108,l*.855,.133,'efe5cf')
            for k in range(19):
                F.box(wall-side*1.065,y+(k-9)*l*.046,lower+.482*h+.53,.056,.062,.92,'c6c1b6')
            for sign in (-1,1):
                F.box(wall-side*.985,y+sign*l*.412,lower+.238*h,.165,.165,.477*h,'d6cdbd')
        # Follow the slope with low terraced retaining walls. The near
        # edge stays behind the sidewalk and the houses remain scenery.
        edge=12.52*side
        for offset in (-4.,0.,4.):
            p=y+offset
            z0=ground(p)-.38
            top=z0+rng.uniform(1.,1.36)
            v=[(edge,p-1.98,z0),(edge,p+1.98,z0),(edge,p+1.98,top),(edge,p-1.98,top)]
            if side==1:v=[v[i] for i in (1,0,3,2)]
            mesh.panel(v,7,'d3c4ac',uv=[(0,0),(.83,0),(.83,.23),(0,.23)])
            F.box(edge+.09*side,p,top+.035,.27,4.03,.12,'ece1c7')
            F.box(edge+.07*side,p-1.91,(z0+top)/2,.23,.22,top-z0,'cbbfaa')
    # Reuse the game's unmodified group exporter for distant scenery.
    # The temporary first pass is never placed in the game's import tree.
    dest=F.OUT
    try:
        with TemporaryDirectory() as tmp:
            F.OUT=Path(tmp)
            F.g.flush('coast')
    finally:
        F.OUT=dest
    mesh.build()
    bpy.ops.export_scene.gltf(filepath=str(dest/'coast.glb'),export_format='GLB',export_vertex_color='ACTIVE',
        export_yup=True,export_cameras=False,export_lights=False)
