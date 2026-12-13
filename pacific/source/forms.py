import bpy, math, random, bmesh
from math import pi,cos,sin,radians,sqrt,tau,atan2
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parents[1]/'game/art'
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(903)
R=random.uniform
C=random.choice
def linear(h):
    if not isinstance(h,str): return h
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def tint(h,f):return tuple(min(x*f,1) for x in linear(h))
class Group:
    def __init__(self):self.geo=defaultdict(lambda:[[],[],[],[]])
    def add(self,vs,fs,col,smooth=False,ma='base'):
        v,f,c,sm=self.geo[ma]
        n=len(v)
        v.extend(vs)
        f.extend(tuple(i+n for i in face) for face in fs)
        c.extend([(*linear(col),1.)]*len(vs))
        sm.extend([smooth]*len(fs))
    def flush(self,label,attributes=None):
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete(use_global=False)
        for ma,(vs,fs,cs,sm) in self.geo.items():
            me=bpy.data.meshes.new(ma)
            me.from_pydata(vs,[],fs)
            me.update()
            color=me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='POINT')
            color.data.foreach_set('color',[a for c in cs for a in c])
            me.polygons.foreach_set('use_smooth',sm)
            if attributes:attributes(ma,me)
            mat=bpy.data.materials.new(name=ma)
            mat.use_nodes=True
            mat.use_backface_culling=ma not in ['leaf','surf','sign']
            p=mat.node_tree.nodes.get('Principled BSDF')
            p.inputs['Base Color'].default_value=(1,1,1,1)
            p.inputs['Roughness'].default_value={'glass':.19,'chrome':.24,'paint':.32,'surf':.3}.get(ma,.82)
            p.inputs['Metallic'].default_value={'glass':.48,'chrome':.82,'paint':.27}.get(ma,0.)
            o=bpy.data.objects.new(ma,me)
            bpy.context.collection.objects.link(o)
            o.data.materials.append(mat)
        print(label,[(k,len(v[1])) for k,v in self.geo.items()],flush=True)
        bpy.ops.export_scene.gltf(filepath=str(OUT/(label+'.glb')),export_format='GLB',export_vertex_color='ACTIVE',export_yup=True,export_cameras=False,export_lights=False)
        self.geo.clear()
g=Group()
def quad(a,b,c,d,col,ma='base'):g.add([a,b,c,d],[(0,1,2,3)],col,False,ma)
def box(x,y,z,w,l,h,col,ma='base',angle=0,slope=0):
    c=cos(angle);s=sin(angle)
    pts=[(x+c*i-s*j,y+s*i+c*j,z+k+j*slope) for k in (-h/2,h/2) for i,j in [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]]
    g.add(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,False,ma)
def pipe(a,b,r,col,ma='base',n=10,r2=None):
    a=Vector(a);b=Vector(b);t=(b-a).normalized()
    u=t.cross(Vector((0,0,1) if abs(t.z)<.88 else (0,1,0))).normalized()
    v=t.cross(u)
    rings=[p+rad*(cos(tau*i/n)*u+sin(tau*i/n)*v) for p,rad in ((a,r),(b,r if r2 is None else r2)) for i in range(n)]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))]
    g.add(rings,faces,col,True,ma)
def line(pts,r,col,ma='base',n=8):
    for a,b in zip(pts,pts[1:]):pipe(a,b,r,col,ma,n)
def zpipe(x,y,z0,z1,r,col,ma='base',n=12,r2=None):pipe((x,y,z0),(x,y,z1),r,col,ma,n,r2)
