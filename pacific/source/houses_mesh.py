"""Geometry and material tools for the Pacific residential block. Metres, Z up."""
from math import cos, sin, tau, pi, floor
import math
import random

import bpy
import numpy as np
from mathutils import Vector

X, Y, Z = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))
AXES=(X,Y,Z)
WALL, ROOF, GLASS, METAL, LIGHT, LEAVES, INTERIOR = range(7)
batches=[]
rng=random.Random(741)
_palette={}


def colour(c,k=1.):
    if isinstance(c,str):
        if c not in _palette:
            def linear(n):
                t=int(c[n:n+2],16)/255.
                return ((t+.055)/1.055)**2.4 if t>.04045 else t/12.92
            _palette[c]=tuple(linear(i) for i in (0,2,4))
        c=_palette[c]
    return tuple(min(1.,a*k) for a in c)


def tile(name,mode):
    """Periodic brush noise and board courses, baked into the GLB."""
    n=512 if mode==ROOF else 256
    y,x=np.mgrid[0:n,0:n]/n
    gen=np.random.default_rng(814+mode)
    def noise(s,t=0):
        t=t or s
        vals=gen.random((s,t))-.5
        a,b=x*s,y*t
        i,j=a.astype(int),b.astype(int)
        u=a-i;v=b-j
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        return (vals[i,j]*(1-u)*(1-v)+vals[(i+1)%s,j]*u*(1-v)+
                vals[i,(j+1)%t]*(1-u)*v+vals[(i+1)%s,(j+1)%t]*u*v)
    broad=noise(5)*.49+noise(17)*.23+noise(41)*.19+noise(n)*.15
    pixels=np.ones((n,n,4),dtype=np.float32)
    if mode==GLASS:
        # Cool reflections above warm timber blinds and a curtain return.
        sky=np.clip((y-.17)*1.34+.1*noise(4),0,1)
        for channel,(lo,hi) in enumerate(zip((.029,.035,.038),(.245,.39,.56))):
            pixels[:,:,channel]=lo+sky**1.3*(hi-lo)
        curtain=np.clip((abs(x-.5)-.28+.061*np.sin(3*y))/.075,0,1)
        pixels[:,:,:3]+=(curtain*(.065+.055*np.cos(x*104)))[:,:,None]
        stripe=(y*27)%1
        pixels[:,:,:3]*=1.-(.31*(stripe<.13))[:,:,None]
        pixels[:,:,:3]+=(.075*np.exp(-((x+y*.52-.93)/.09)**2))[:,:,None]
        pixels[:,:,:3]*=(.58+.42*np.clip(np.minimum(1-y,x)*9,0,1))[:,:,None]
    else:
        if mode==ROOF:
            row=np.floor(y*14)
            s=(x*8+.5*(row%2))%1
            v=(y*14)%1
            tiles=gen.uniform(.49,.94,(14,8))
            value=tiles[row.astype(int),np.floor((8*x+.5*(row%2))%8).astype(int)]
            value*=.96-.42*v**4
            value*=np.where((s<.022)|(v>.952),.33,1)
            value+=broad*.19+noise(n)*.18
        elif mode==LEAVES:
            value=.66+noise(34)*.6+noise(110)*.41+.42*broad
        else:
            grain=noise(13,145)+noise(5,73)*.61
            value=.84+.30*broad+.086*grain+noise(n)*.052
            value-=np.clip((broad-.16)*.91,0,.24)
        pixels[:,:,:3]=np.clip(value,.03,1)[:,:,None]
    image=bpy.data.images.new(name,n,n,alpha=False)
    image.colorspace_settings.name="sRGB"
    image.pixels.foreach_set(np.clip(pixels,0,1).ravel())
    image.file_format="PNG"
    image.pack()
    return image


def surface(name,mode,rough,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.use_backface_culling=True
    nodes=m.node_tree.nodes
    surface=nodes.get("Principled BSDF")
    surface.inputs["Metallic"].default_value=metal
    surface.inputs["Roughness"].default_value=rough
    if mode==INTERIOR:
        surface.inputs["Emission Color"].default_value=(.068,.029,.009,1)
        surface.inputs["Emission Strength"].default_value=1.
    if mode==LIGHT:
        surface.inputs["Emission Color"].default_value=(1,.55,.175,1)
        surface.inputs["Emission Strength"].default_value=2.2
    if mode in (WALL,ROOF,GLASS,LEAVES):
        tex=nodes.new("ShaderNodeTexImage")
        tex.image=tile(name,mode)
        # GLTF exports the active COLOR_0 attribute alongside the diffuse map.
        m.node_tree.links.new(tex.outputs["Color"],surface.inputs["Base Color"])
    return m


def create_materials():
    return [surface(name,i,r,m) for i,(name,r,m) in enumerate([
        ("Brushed paint and masonry",.74,0),("Overlapping asphalt shingles",.82,0),
        ("Pacific window reflection",.225,.21),("Enamel and hardware",.39,.36),
        ("Lit fixtures",.4,.08),("Garden",.94,0),("Amber practical bounce",.68,0)])]


class Geometry:
    def __init__(self,material):
        self.material=material
        self.points=[];self.faces=[];self.colors=[];self.uv=[]

    def poly(self,vertices,tone,uv=None,factors=None):
        p=len(self.points)
        self.points.extend(vertices)
        self.faces.append(range(p,p+len(vertices)))
        if uv is None:
            a,b,c=(Vector(v) for v in vertices[:3])
            n=(b-a).cross(c-a)
            largest=max(range(3),key=lambda j:abs(n[j]))
            i,j=((1,2),(0,2),(0,1))[largest]
            uv=[(v[i]*.63,v[j]*.63) for v in vertices]
        self.uv.extend(uv)
        rgb=colour(tone)
        if factors is None:
            self.colors.extend([(*rgb,1.)]*len(vertices))
        else:
            self.colors.extend([(*colour(rgb,t),1.) for t in factors])

    def flush(self):
        mesh=bpy.data.meshes.new(self.material.name)
        mesh.from_pydata(self.points,[],self.faces)
        mesh.update()
        mesh.materials.append(self.material)
        layer=mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv",np.asarray(self.uv,dtype=np.float32).ravel())
        color=mesh.color_attributes.new(name="Color",type="BYTE_COLOR",domain="CORNER")
        color.data.foreach_set("color",np.asarray(self.colors,dtype=np.float32).ravel())
        obj=bpy.data.objects.new(self.material.name,mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def begin(mats,seed):
    batches.clear()
    rng.seed(5513+seed)
    for m in mats:batches.append(Geometry(m))


def finish():
    return [b.flush() for b in batches if b.points]


def face(p,c,mat=WALL,uv=None,ao=None):
    batches[mat].poly(p,c,uv,ao)


def box(x,y,z,w,d,h,c,mat=WALL,b=0.,axes=AXES,ao=.87):
    """Mill the section around the longest edge. Tint the bottom return."""
    if min(w,d,h)<.00001:return
    pos=Vector((x,y,z))
    sizes=(w*.5,d*.5,h*.5)
    k=max(range(3),key=lambda i:sizes[i])
    i,j=(k+1)%3,(k+2)%3
    r,s,l=sizes[i],sizes[j],sizes[k]
    u,v,t=axes[i],axes[j],axes[k]
    if b:
        b=min(b,r*.59,s*.59)
        profile=[(r,-s+b),(r,s-b),(r-b,s),(-r+b,s),(-r,s-b),(-r,-s+b),(-r+b,-s),(r-b,-s)]
    else:
        profile=[(r,-s),(r,s),(-r,s),(-r,-s)]
    rings=[[pos+u*a+v*b+t*q for a,b in profile] for q in (-l,l)]
    low,high=rings
    face(low[::-1],c,mat);face(high,c,mat)
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        pts=(low[i],low[j],high[j],high[i])
        face(pts,c,mat,ao=[ao if p.z<z else 1. for p in pts])


def rail(a,b,w,c,mat=WALL,d=None,bevel=0):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    right=axis.cross(Z)
    right=right.normalized() if right.length>.001 else X
    box(*((a+b)*.5),w,d or w,(a-b).length,c,mat,bevel,(right,axis.cross(right),axis))


def tube(a,b,r,c,mat=METAL,n=8,r2=None):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    u=axis.orthogonal().normalized()
    v=axis.cross(u)
    rings=[[pos+(u*cos(i*tau/n)+v*sin(i*tau/n))*radius for i in range(n)]
           for pos,radius in ((a,r),(b,r if r2 is None else r2))]
    lo,hi=rings
    face(lo[::-1],c,mat);face(hi,c,mat)
    for i in range(n):
        j=(i+1)%n
        face([lo[i],lo[j],hi[j],hi[i]],c,mat,ao=[.72,.72,1,1])


def namesign(text,x,y,z,size,c):
    data=bpy.data.curves.new("House numbers","FONT")
    data.body=text
    data.align_x="CENTER"
    data.align_y="CENTER"
    data.extrude=.006
    data.size=size
    obj=bpy.data.objects.new("Cast brass number",data)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler=(pi*.5,0,pi*.5)
    obj.location=(x,y,z)
    bpy.context.view_layer.update()
    mesh=obj.to_mesh()
    for f in mesh.polygons:
        face([obj.matrix_world@mesh.vertices[i].co for i in f.vertices],c,METAL)
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(data)
