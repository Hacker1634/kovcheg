import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from forms import *
from terraces import export_coast
water=-32
# A single sheet of water, cut along the quay. Invisible water underneath
# the whole uphill district would still run the full sun and ripple shader.
for left,right,near in [(-1550,-100,-87),(-100,100,75.88),(100,1550,-87)]:
    z=water-.01
    quad((left,near,z),(right,near,z),(right,1413,z),(left,1413,z),'278bbc','surf')
# A narrow suspension bridge crossing the bay.
paint='e1d8bf'
start,end=-18,412
deck=7
for x in [81,222]:
    box(x,590,water+.44,12,22,6,'d6cabe')
    box(x,590,water+4.4,8,18,3.8,'b9b2af')
    for s in [-1,1]:
        y=590+s*6
        box(x,y,6,2.4,2.4,72,'c2b9ae')
        for q in (-1,1):box(x+q*.81,y-1.26,6,.42,.4,72,paint)
        for h in (11,26,38,41):
            box(x,y,h,3.12,3,1.3,paint)
    for h in (-4,13,26,40):
        box(x,590,h,2,12,1.6,paint)
        for s in [-1,1]:
            pipe((x,590+s*5.2,h-8),(x,590-s*5.2,h-.8),.64,paint,'base',6)
for s in [-1,1]:
    y=590+s*6
    for a,b,lo,hi,sag in [(start,81,12,42,11),(81,222,42,42,29),(222,end,42,12,14)]:
        def cable(t):return (a+(b-a)*t,y,lo+(hi-lo)*t-4*t*(1-t)*sag)
        line([cable(j/48) for j in range(49)],.48,'f5ddbc','base',7)
        for i in range(1,34):
            x1,y1,h=cable(i/34)
            zpipe(x1,y1,deck,h,.184,'e6daca','base',5)
box(197,590,deck,430,12,2.5,'988980')
box(197,590,deck+1.25,430,13,.63,paint)
for y in [584,596]:
    box(197,y,deck-1.85,430,.64,.65,paint)
    for i in range(108):
        x=start+4*i
        pipe((x,y,deck-1.69),(x+2,y,deck+.71),.24,paint,'base',5)
for x in [1,36,293,360,411]:box(x,590,-13,4,10,37,'b9aa9d')
# Shift the entire bridge so both towers are visible in the opening view.
for data in g.geo.values():
    data[0][:]=[(x-32,y,z+1) if abs(y-590)<16 else (x,y,z) for x,y,z in data[0]]
# Downtown. Varying setbacks, curtain walls, roof crowns, masts.
def tower(x,y,h,w,l,hue):
    z=-25
    mat=C(['9e9ea2','c1b09d','d4c7b9','c4cbd0'])
    box(x,y,z+h*.5,w,l,h,hue,'city')
    if h>40:
        for i in (-1,1):
            box(x+i*w*.474,y,z+h*.5,w*.047,l+.46,h+.82,mat)
        for hh in [h-.32,h-2.7,h*.46]:
            box(x,y,z+hh,w+.39,l+.39,.51,mat)
        box(x,y,z+h+.33,w+.36,l+.32,.42,'b5bcc1')
    box(x,y,z+h+1.1,w*.54,l*.62,2.92,'b5aca2')
    if R(0,1)<.25:zpipe(x,y,z+h,z+h+R(3,10),.28,'afafaf')
for i in range(135):
    x=R(-330,16);y=R(390,668)
    h=R(19,77) if y>451 else R(12,48)
    if x>0:h*=.57
    tower(x,y,h,R(9,24),R(11,25),C(['617488','527da2','536577','a1a1a3','a69c96','66859d','6b908d']))
for x,y,h,w,c in [(-135,531,106,22,'7596aa'),(-112,534,135,24,'4d96bd'),(-71,548,102,19,'6191ad'),(-153,582,84,21,'545b62'),(-97,571,97,26,'609bb8'),(-12,528,79,23,'6d8baf')]:
    tower(x,y,h,w,22,c)
# Distinctive tapered glass tower.
for i in range(40):
    z=-24+i*3.4
    r=11.7-5.8*(i/40)**2
    zpipe(-38,531,z,z+3.45,r,'547c9b','city',12,r-.21)
    zpipe(-38,531,z+3.27,z+3.46,r+.07,'a2c6d6','base',12)
for i in range(6):
    line([(-38+cos(i*pi/3+j*.17)*(11.9-5.8*(j/12)**2),531+sin(i*pi/3+j*.17)*(11.9-5.8*(j/12)**2),-24+136*j/12) for j in range(13)],.53,'cfdee6','base',6)
box(-162,560,-29.3,408,363,6,'485348')
for i in range(90):
    x=R(-270,36)
    y=R(354,390)
    h=R(3.2,15.)
    box(x,y,-32+h*.5, R(4,12),11,h,C(['bcb29b','b19483','756e64','92a095']),'city')
# Keep the original seed sequence for the mountains and sailboats.
lots=[]
for side in [-1,1]:
    for row in range(10):
        for j in range(13):
            y=52+j*13+R(0,4)
            x=(21+row*14+R(0,3))*side
            w=R(8,12);l=R(8,12);z=-.125*(y-10)+R(3.2,8.5)
            if row>2:z+=R(1,5)+3*sin(y*.083+x*.07)
            # Preserve the skyline seed while leaving the four playable lots clear.
            if (row<2 and j==0) or y+l/2>75 or abs(x)+w/2>99:
                C(range(6))
                C(range(6))
                continue
            lots.append((side,row,j,x,y,z,w,l,C(range(6)),C(range(6))))
# Folded ridgelines and dry scrub, softened by aerial perspective.
for layer in range(3):
    verts=[];cols=[]
    for i in range(501):
        x=(i-250)*5.5
        h=97+sin(x*.012+layer*4)*24+sin(x*.043+layer)*5+sin(x*.005)*16+R(-2,2)+14*layer
        for j in range(13):
            y=795+177*layer+j*34+R(-3,3)+12*sin(x*.016+j*.72)
            z=water-10+(h+R(-3,3))*(j/12)**.85+sin(x*.025+j*.47)*6
            verts.append((x,y,z))
    for i in range(500):
        for j in range(12):
            k=i*13+j
            a,b,c,d=[verts[k+t] for t in (0,13,14,1)]
            color=C(['96836d','898360','768274','6a7865','797c68']) if layer==0 else '78899a'
            g.add([a,b,c,d],[(0,1,2),(0,2,3)],tint(color,R(.82,1.19)),False,'hills')
for i in range(20):
    x=R(4,235);y=R(274,524)
    box(x,y,water+.6,5.5,1.8,1,'f3ece0')
    zpipe(x,y,water,water+9,.062,'ede1da')
    g.add([(x-2.8,y,water+1.7),(x,y,water+1.7),(x,y,water+8.8)],[(0,1,2)],'fff7eb',False,'sign')
# The tide now meets the playable seawall. Raise all distant scenery
# as a group, before adding the district houses, which stay on the slope.
for data in g.geo.values():
    data[0][:]=[(x,y,z+32+(-10.65+1.64)/.91+.01) for x,y,z in data[0]]
export_coast(lots)
