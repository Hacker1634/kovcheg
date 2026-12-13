extends RefCounted
## Compact spatial index for the fixed, orthogonal downtown lots.
## Dimensions below are in the source meshes' local Blender axes and metres.
const MAIN=Rect2(-7.01,-70.,14.04,104.)
const CROSS=Rect2(-52.,-34.6,104.,9.2)
const UPPER_FLOOR=4.72
const UPPER_CEILING=7.57
const STAIR_BASE=-6.98
const STAIR_TOP=-11.22
var cases:Array[Vector3]=[]
var case_levels:Array[int]=[]
var case_cells={}
var case_yaws:Array[float]=[]
var lamps:Array[Vector3]=[]
var entries:Array[Vector3]=[]
var inwards:Array[Vector2]=[]
var homes:Array[Lot]=[]
var harbor=preload("res://harbor.gd").new()
var cells={}
var concrete:StandardMaterial3D

# Five additional residential positions, in local floor-plan metres. The
# first two columns are the lot index and floor point, the third is facing.
# Keep them first so the original case rewards and rival assignments stay put.
const ROOM_CASES=[
    [1,Vector2(-11.21,2.84),Vector2.RIGHT],
    [0,Vector2(-7.65,.55),Vector2.DOWN],
    [7,Vector2(-11.18,2.84),Vector2.RIGHT],
    [10,Vector2(-7.89,.57),Vector2.DOWN],
    [5,Vector2(-11.17,2.84),Vector2.RIGHT]
]

func finish_cases():
    for i in ROOM_CASES.size():
        var spot=ROOM_CASES[i]
        var lot=homes[spot[0]]
        var p:Vector2=spot[1]
        var face=lot.transform.basis_xform(spot[2])
        cases.insert(i,lot.world(p.x,p.y,lot.height(p)))
        case_yaws.insert(i,rad_to_deg(atan2(face.x,face.y)))
    case_levels.resize(cases.size())
    case_levels.fill(0)
    for lot in homes:
        lot.upper_case=cases.size()
        cases.append(lot.world(-6.46,1.02,UPPER_FLOOR))
        var facing=lot.transform.basis_xform(Vector2.LEFT)
        case_yaws.append(rad_to_deg(atan2(facing.x,facing.y)))
        case_levels.append(1)
    harbor.install(self)
    for n in cases.size():
        var c=cases[n]
        for i in range(floori((c.x-1.)*.125),floori((c.x+1.)*.125)+1):
            for j in range(floori((c.z-1.)*.125),floori((c.z+1.)*.125)+1):
                var idx=i*256+j
                if not case_cells.has(idx):case_cells[idx]=[]
                case_cells[idx].append(n)

# Each path is a connected box of valid player centres. Split at doors and
# furniture so a runner can slide along the jamb without entering a wall.
# Vector4 limits are xmin, xmax, ymin, ymax in the local horizontal plane.
const HOME=[
    # Counter, sideboard, table and the low bench under the vault window.
    # The open end of the sideboard really is a recess by the front door.
    Vector4(-11.49,-5.91,.28,1.87),
    Vector4(-6.66,-5.91,-.26,1.87),
    Vector4(-11.51,-6.43,1.861,1.955),
    Vector4(-11.51,-10.075,1.95,3.396),
    Vector4(-7.825,-6.43,1.95,3.396),
    # Clear the last 4 cm of the low first riser on the vault's landing
    # side. The standing-height stair post is farther back, at -7.09.
    Vector4(-6.663,-6.425,3.385,3.83),
    Vector4(-6.61,-6.425,3.82,4.95),
    Vector4(-6.61,-5.985,4.12,4.95),
    Vector4(STAIR_TOP,-6.41,4.25,4.95),
    # The folded door jambs project from the wall, and the two flower pots
    # are on the porch, outside the bay window. Retain the vault landing.
    Vector4(-5.94,-4.69,.081,1.179),
    Vector4(-4.70,-3.955,-.275,1.687),
    Vector4(-4.56,-3.955,-.275,4.935),
    Vector4(-4.748,-3.955,2.833,4.24),
    Vector4(-3.97,-2.81,.335,.925),
    Vector4(-2.82,.01,.304,.956),
    # Garage. At the ends of the shelving there is space on both sides
    # of the striped stall. The gate tracks only narrow the actual doorway.
    Vector4(-11.337,-5.10,-4.395,-1.929),
    Vector4(-11.337,-9.61,-4.977,-4.38),
    Vector4(-11.337,-9.697,-1.94,-1.445),
    Vector4(-6.45,-5.172,-1.94,-1.445),
    Vector4(-5.815,-5.172,-4.977,-4.38),
    Vector4(-5.18,-3.86,-4.544,-1.887),
    Vector4(-3.868,.01,-4.704,-1.714)
]
# The two planes meet at the open end of the landing. The long side of
# the stairwell stays closed on both floors even during a sprint or jump.
const UPPER=[
    Vector4(-12.109,-11.65,2.21,4.95),
    Vector4(-12.109,STAIR_TOP,4.25,4.95),
    Vector4(-12.109,-6.011,2.21,3.378),
    Vector4(-11.63,-6.011,1.93,3.378),
    Vector4(-11.63,-11.295,.24,2.23),
    Vector4(-8.395,-6.011,.325,3.378),
    # Short section in front of the window seat ends at the stair guard.
    Vector4(-6.55,-6.011,3.37,3.852)
]
const DINER=[
    # The handrails are farther apart than the door handles. The folded
    # door leaves continue into the restaurant, past the facade.
    Vector4(-.01,1.135,-5.764,-4.05),
    Vector4(1.12,3.063,-5.452,-4.362),
    Vector4(3.043,9.642,-6.05,-4.05),
    Vector4(3.043,6.01,-4.06,-2.965),
    Vector4(4.235,6.01,-2.97,6.05),
    Vector4(6.,9.642,4.99,6.05),
    Vector4(9.115,9.642,-4.06,5.01),
    # Rounded counter ends and the last two stools. Avoid blocking the
    # overhang as if there were an extra stool right at either end.
    Vector4(5.997,6.73,-4.08,-3.75),
    Vector4(5.997,6.73,4.64,5.01),
    Vector4(6.7,7.058,-4.094,-3.97),
    Vector4(6.7,7.058,4.91,5.013),
    Vector4(8.792,9.14,-4.09,-3.97),
    Vector4(8.792,9.14,4.91,5.013)
]

# For visibility and camera use the actual wall, header, furniture and glass
# heights. Each record is [xmin, xmax, ymin, ymax, bottom, top].
const HOUSE_SOLIDS=[
    [-12.81,-12.63,-5.53,5.56,-.1,4.49],
    [-12.81,-5.31,5.38,5.56,-.1,4.49],
    [-12.81,-4.41,-5.53,-5.35,-.1,4.15],
    [-12.81,-4.41,-1.07,-.69,-.1,4.49],
    [-5.49,-5.31,-.87,-.29,-.1,4.49],
    [-5.49,-5.31,1.55,5.56,-.1,4.49],
    [-5.49,-5.31,-.29,1.55,3.99,4.49],
    [-4.65,-4.25,-5.53,-4.91,-.1,4.15],
    [-4.65,-4.25,-1.52,-.89,-.1,4.15],
    [-4.65,-4.25,-4.91,-1.52,3.43,4.15],
    # Rear counters stop below the glass. Only the tall shelving between
    # windows reaches the upper cupboards.
    [-12.63,-11.89,-.69,5.38,1.54,2.428],
    [-12.63,-11.89,-.69,.019,2.428,3.94],
    [-12.63,-11.89,1.513,2.986,2.428,3.94],
    [-12.63,-11.89,4.528,5.38,2.428,3.94],
    [-10.84,-7.04,-.69,-.086,1.54,2.18],
    # Interior window stools and the reveal of the retracted front door.
    [-5.62,-5.30,2.16,4.93,2.123,2.21],
    [-5.49,-5.073,-.447,-.286,1.54,3.994],
    [-5.49,-5.073,1.546,1.707,1.54,3.994],
    [-5.49,-5.076,-.407,1.667,3.988,4.16],
    [-5.237,-4.925,2.06,2.463,1.54,2.167],
    [-5.237,-4.925,4.608,5.013,1.54,2.167],
    # Upper room shell, furniture and the guard around the cut-out.
    [-12.81,-12.63,-.87,5.56,4.49,7.65],
    [-12.81,-5.31,5.38,5.56,4.49,7.65],
    [-12.81,-5.31,-.87,-.69,4.49,7.65],
    [-5.49,-5.31,-.87,5.56,4.49,7.65],
    [-11.54,-10.96,-.66,-.13,4.72,5.33],
    [-8.73,-8.15,-.66,-.13,4.72,5.33],
    [-8.08,-5.98,-.69,-.042,4.72,6.97],
    [-12.63,-12.,-.54,1.84,4.72,5.54],
    [-6.84,-5.49,4.222,5.38,4.72,5.28],
    [-11.25,-6.94,3.78,3.86,4.49,5.72],
    [-7.02,-6.94,3.8,5.38,4.49,5.72],
    [-6.056,-5.49,2.24,3.75,1.54,2.095],
    [-6.01,-5.557,3.414,3.606,2.095,2.335],
    [-9.105,-6.67,-5.35,-4.78,.94,3.39],
    [-9.24,-9.17,-4.83,-4.76,.94,3.41],
    [-6.255,-6.18,-4.83,-4.76,.94,3.41],
    [-9.33,-6.825,-1.563,-1.07,.94,3.39],
    [-12.61,-11.707,-4.909,-1.51,.94,1.908],
    [-12.61,-12.20,-4.92,-1.50,1.908,3.13],
    [-12.61,-11.707,-4.909,-1.51,3.04,3.135],
    [-12.415,-12.00,-4.74,-1.71,3.135,3.54],
    [-4.806,-4.611,-5.03,-4.929,.94,3.6],
    [-4.806,-4.611,-1.49,-1.412,.94,3.6],
    [-5.948,-5.73,-3.96,-2.46,3.237,3.382],
    [-4.41,-.36,-5.28,-5.10,-.1,1.12],
    [-4.41,-.36,-1.31,-1.12,-.1,1.04],
    [-3.49,-3.27,-.82,-.11,1.38,2.58],
    [-3.49,-3.27,1.36,5.48,1.38,2.58],
    [-5.31,-3.27,-.82,-.64,1.38,2.58],
    [-5.31,-3.27,5.30,5.48,1.38,2.58],
    [-3.57,-3.19,-.894,-.515,1.54,4.33],
    [-3.57,-3.19,-.41,-.03,1.54,4.33],
    [-3.57,-3.19,1.29,1.68,1.54,4.33],
    [-3.57,-3.19,3.37,3.75,1.54,4.33],
    [-3.57,-3.19,5.17,5.52,1.54,4.33]
]
# Distinct floor plans and visibility silhouettes for the three houses.
# Values from the three furniture sets in houses_rooms and houses_upper.
const ROOM_SOLIDS={
    "home_blue":[
        [-9.71,-8.19,2.32,3.20,1.54,2.02],
        [-7.765,-7.335,-.608,-.181,2.18,2.85],
        [-10.926,-8.764,-.69,1.56,4.72,5.385],
        [-10.918,-8.77,-.69,-.438,5.385,5.96]
    ],
    "home_yellow":[
        [-9.71,-8.19,2.32,3.20,1.54,2.266],
        [-12.63,-11.856,-.605,.504,2.428,3.654],
        [-10.73,-7.139,-.652,-.25,2.962,3.922],
        [-10.73,-8.963,-.61,1.007,4.72,5.635],
        [-10.316,-9.375,1.085,1.523,4.72,5.265]
    ],
    "home_rose":[
        [-9.71,-8.19,2.32,3.20,1.54,2.10],
        [-10.90,-8.792,-.632,.415,4.72,5.345],
        [-10.88,-8.81,-.632,-.118,5.345,5.826],
        [-10.735,-8.955,.884,1.499,4.72,5.16]
    ]
}
const DINER_SOLIDS=[
    [2.26,2.43,-8.14,-5.827,-.2,4.21],
    [2.26,2.43,-3.987,8.14,-.2,4.21],
    [2.35,10.18,8.04,8.2,-.2,4.21],
    [2.35,10.18,-8.2,-8.04,-.2,4.21],
    [10.05,10.29,-8.2,8.2,-.2,4.21],
    [1.50,2.52,-7.207,-5.827,-.2,4.07],
    [1.50,2.52,-3.987,-2.607,-.2,4.07],
    [2.50,2.675,-5.973,-5.867,1.16,3.84],
    [2.50,2.675,-3.947,-3.841,1.16,3.84],
    [1.53,2.71,-5.827,-3.987,3.86,4.07],
    [2.45,3.866,-2.60,6.50,1.16,1.963],
    [3.36,10.05,-7.90,-6.419,1.16,1.963],
    [3.36,10.05,6.419,7.90,1.16,1.963],
    [7.10,8.75,-3.53,4.47,1.16,2.28],
    [7.286,8.564,-3.683,4.623,1.16,2.28],
    [7.632,8.304,-3.14,-2.08,2.28,2.884],
    [7.88,8.39,-1.21,-.407,2.28,2.77],
    [6.873,7.11,-3.404,4.293,1.16,1.499]
]
const DOOR=.63
const DRIVE=-3.215
const CAFE=-4.907

# One record per actual opening. Local coordinates follow the Blender floor
# plan. The pane state belongs to this lot, even when two lots share a GLB.
class Pane:
    var center:Vector2
    var normal:Vector2
    var tangent:Vector2
    var half:float
    var bottom:float
    var top:float
    var broken=false
    var vault=false
    var view:Node3D
    var batch:MultiMesh
    var index:int

    func _init(c:Vector2,n:Vector2,width:float,low:float,high:float,passage=false):
        center=c
        normal=n
        tangent=Vector2(-n.y,n.x)
        half=.5*width
        bottom=low
        top=high
        vault=passage

    func covers(p:Vector2,h:float,margin=0.)->bool:
        var delta=p-center
        return (absf(normal.dot(delta))<=.091+margin and absf(tangent.dot(delta))<=half-margin
            and h>=bottom+margin and h<=top-margin)

class Lot:
    var diner=false
    var transform:Transform2D
    var inverse:Transform2D
    var base:float
    var bridge=0.
    var paths:Array[Rect2]=[]
    var upper_paths:Array[Rect2]=[]
    var upper_case=-1
    var bounds:Rect2
    var solids:Array[AABB]=[]
    var camera_boxes:Array[AABB]=[]
    var panes:Array[Pane]=[]
    var first:int
    var walk_start:float

    func world(x:float,y:float,h:float)->Vector3:
        var w=transform*Vector2(x,y)
        return Vector3(w.x,base+h,w.y)

    func path(x0:float,x1:float,y0:float,y1:float):
        paths.append(Rect2(x0,y0,x1-x0,y1-y0))

    func stairs(p:Vector2)->bool:
        return not diner and p.y>=3.82 and p.y<=5.38 and p.x>=STAIR_TOP and p.x<=STAIR_BASE

    func stair_y(x:float)->float:
        # Continuous foot contact over 18 treads, with half a riser at their centres.
        return lerpf(1.54,UPPER_FLOOR,clampf((STAIR_BASE-x)/(STAIR_BASE-STAIR_TOP)+.5/18.,0.,1.))

    func height(p:Vector2,level=0)->float:
        if not diner:
            if level==1:return UPPER_FLOOR
            if stairs(p):return stair_y(p.x)
        if diner:
            if p.x>=1.708:return 1.16
            var approach=-p.y*.125
            if p.x<.008:return approach
            return maxf(approach,.576+.146*floorf((p.x-.008)/.34))
        if p.x>=0.:
            if bridge>0.:return -.125*p.y*clampf(1.-p.x/bridge,0.,1.)
            return -.125*p.y
        if p.y< -1.:
            return lerpf(-.125*p.y,.94,minf(1.,-p.x/4.41))
        if p.x<=-3.27:return 1.54
        if p.x>-.47:return lerpf(-.125*p.y,-.07875,-p.x/.47)
        return -.07875+.161875*clampf(ceilf((-.47-p.x)*9./2.8),1.,9.)

    func ceiling(p:Vector2,level=0)->float:
        if not diner and (level==1 or stairs(p)):return UPPER_CEILING
        if diner:
            if p.x<1.53:return INF
            if p.x<2.71:return 3.86
            return 4.07
        if p.y< -1.:
            if p.x> -4.25:return INF
            if p.x> -4.65:return 3.43
            if absf(p.x+5.839)<.109 and absf(p.y-DRIVE)<.746:return 3.239
            return 3.55 if p.x> -7.65 else 4.15
        if p.x> -3.2:return INF
        if p.x> -5.31:return 4.07
        if p.x> -5.49:return 3.99
        return 4.49

    func contains(p:Vector2,extra:float)->bool:
        if diner:
            return (p.x>=2.35-extra and p.x<=10.05+extra and absf(p.y)<=8.04+extra) or (
                p.x>=walk_start-extra and p.x<=2.4 and absf(p.y-CAFE)<=1.30+extra)
        if p.x< -12.81-extra or p.x>walk_start+extra:return false
        if p.y< -1.:
            return absf(p.y-DRIVE)<=(2.30 if p.x< -4.41 else 1.90)+extra
        return absf(p.y-DOOR)<=.78+extra or (p.x<=-3.27+extra and p.y>=-.87-extra and p.y<=5.56+extra)

    func glass(p:Vector2,h:float,margin=0.)->bool:
        if diner:
            if margin>0.:return false
            if h<2.222 or h>4.09:return false
            if p.x>=2.25 and p.x<=2.44 and ((p.y>=-7.03 and p.y<=-6.60) or (p.y>=-3.22 and p.y<=7.03)):return true
            return absf(p.y)>=8.04 and p.x>=3.36 and p.x<=9.57
        for pane in panes:
            if pane.broken and pane.covers(p,h,margin):return true
        return false

    func intersects(p:Vector2,h:float,r:float)->bool:
        var pt=Vector3(p.x,p.y,h)
        var boxes=camera_boxes if r>0. else solids
        for box in boxes:
            if not box.has_point(pt):continue
            if glass(p,h,r):continue
            return true
        if not contains(p,.22 if r>0. else 0.):return false
        if not diner and p.x<=-5.31 and p.y>=-.87 and p.y<=5.56:
            if stairs(p):
                var surface=stair_y(p.x)
                return h<surface+r or h>=UPPER_CEILING-r or (p.y<3.86+r and h<=surface+1.00+r)
            if h>=4.49-r:
                return h<=UPPER_FLOOR+r or h>=UPPER_CEILING-r
        var floor_y=height(p)
        if h<floor_y+(.221 if r>0. else 0.) or h>=ceiling(p)-r:return true
        if r==0. or h<floor_y+1.10+r:
            if diner and p.x>=.17 and p.x<1.91 and absf(absf(p.y-CAFE)-1.299)<.052+r:return h<floor_y+1.10+r
            if not diner and p.x>=-3.27 and p.x<-.46 and absf(absf(p.y-DOOR)-.776)<.07+r:return h<floor_y+1.04+r
        return false

func key(p:Vector2)->int:
    return floori(p.x*.125)*256+floori(p.y*.125)

func register_building(obj:Node3D,kind:String,camera_radius:float):
    var lot=Lot.new()
    var t=obj.global_transform
    var x=Vector2(t.basis.x.x,t.basis.x.z).round()
    var y=-Vector2(t.basis.z.x,t.basis.z.z).round()
    var origin=Vector2(t.origin.x,t.origin.z)
    lot.transform=Transform2D(x,y,origin)
    lot.inverse=lot.transform.affine_inverse()
    lot.diner=kind=="diner"
    lot.base=t.origin.y
    lot.first=entries.size()
    var cross_road=absf(x.y)>.9
    if cross_road:
        lot.bridge=absf(origin.y+30.)-6.1
        bridge(obj,lot,-.146,1.409)
        bridge(obj,lot,-5.116,-1.318)
    # Join the actual sidewalk or cross street with a small overlap.
    lot.walk_start=lot.bridge+1.66 if cross_road else absf(origin.x)-6.75
    if lot.diner:lot.walk_start=-lot.walk_start
    for b in (DINER if lot.diner else HOME):
        lot.path(b.x,b.y,b.z,b.w)
    var objects:Array=DINER_SOLIDS.duplicate() if lot.diner else HOUSE_SOLIDS.duplicate()
    if lot.diner:
        # Tops are low enough to see across. Only the upholstered backs
        # and the individual stool seats reach into the sight line.
        for booth in [-1.481,.801,3.083,5.365]:
            for side in [-1.,1.]:
                var seat=booth+.998*side
                objects.append([2.48,3.852,seat-.111,seat+.111,1.963,2.52])
        for side in [-1.,1.]:
            for booth in [4.474,6.732,8.99]:
                for offset in [-.998,.998]:
                    var seat=booth+offset
                    objects.append([seat-.111,seat+.111,7.12*side-.691,7.12*side+.691,1.963,2.52])
        for i in 8:
            var stool=-3.03+.995*i
            objects.append([6.382,6.884,stool-.25,stool+.25,1.16,2.02])
        lot.path(lot.walk_start,.015,CAFE-.86,CAFE+.86)
        lot.bounds=Rect2(lot.walk_start-.4,-8.6,11.-lot.walk_start,17.2)
        entries.append(lot.world(-.57,CAFE,-.125*CAFE))
        inwards.append(x)
        cases.append(lot.world(9.34,-5.27,1.16))
        cases.append(lot.world(5.,5.55,1.16))
        case_yaws.append(rad_to_deg(atan2(-x.x,-x.y)))
        case_yaws.append(case_yaws.back())
        for lamp in [Vector3(4.93,-4.91,3.486),Vector3(4.93,.39,3.486),Vector3(4.93,5.53,3.486),Vector3(7.74,-3.03,3.256),Vector3(7.74,.95,3.256),Vector3(7.74,2.94,3.256)]:
            lamps.append(lot.world(lamp.x,lamp.y,lamp.z))
    else:
        homes.append(lot)
        for b in UPPER:
            lot.upper_paths.append(Rect2(b.x,b.z,b.y-b.x,b.w-b.z))
        objects.append_array(ROOM_SOLIDS[kind])
        if kind=="home_yellow":
            # The piano is narrower than the bed, with a separate stool.
            lot.upper_paths.append(Rect2(-11.305,.24,.205,1.701))
            lot.upper_paths.append(Rect2(-8.596,.325,.215,1.616))
            lot.upper_paths.append(Rect2(-11.11,1.38,.425,.56))
            lot.upper_paths.append(Rect2(-9.008,1.38,.42,.56))
        elif kind=="home_rose":
            lot.upper_paths.append(Rect2(-11.29,.797,.185,1.145))
            lot.upper_paths.append(Rect2(-8.58,.797,.195,1.145))
        if kind!="home_yellow":lot.path(-11.51,-11.208,-.259,.293)
        for i in 6:
            var x0=STAIR_TOP+.012+.517*i
            objects.append([x0,x0+.514,3.767,4.413,1.54,4.048-.387*i])
        for y0 in [.73,3.94]:
            objects.append([-12.63,-12.474,y0-.92,y0+.92,5.401,5.498])
            objects.append([-5.646,-5.49,y0-.92,y0+.92,5.401,5.498])
        lot.panes.append(Pane.new(Vector2(-5.4,3.54),Vector2.RIGHT,2.513,2.166,4.14,true))
        for cx in [-7.27,-10.984]:
            lot.panes.append(Pane.new(Vector2(cx,5.47),Vector2.DOWN,1.466,2.338,3.858))
        for cy in [.75,3.778]:
            lot.panes.append(Pane.new(Vector2(-12.72,cy),Vector2.LEFT,1.45,2.394,3.874))
        for cy in [.73,3.94]:
            lot.panes.append(Pane.new(Vector2(-5.4,cy),Vector2.RIGHT,1.56,5.47,7.02))
            lot.panes.append(Pane.new(Vector2(-12.72,cy),Vector2.LEFT,1.56,5.47,7.02))
        for cx in [-7.38,-10.73]:
            lot.panes.append(Pane.new(Vector2(cx,5.47),Vector2.DOWN,1.56,5.47,7.02))
        lamps.append(lot.world(-9.03,1.98,7.15))
        lamps.append(lot.world(-8.64,4.59,7.20))
        lot.path(-.02,lot.walk_start,.227,1.036)
        lot.path(-.02,lot.walk_start,-4.704,-1.714)
        lot.bounds=Rect2(-13.15,-5.95,lot.walk_start+13.55,11.9)
        for fy in [DOOR,DRIVE]:
            var px=lot.bridge+1.57 if cross_road else .63
            entries.append(lot.world(px,fy,-.096 if cross_road else -.125*fy))
            inwards.append(-x)
            case_yaws.append(rad_to_deg(atan2(x.x,x.y)))
        cases.append(lot.world(-10.72,.76,1.54))
        cases.append(lot.world(-10.4,-3.22,.94))
        for lamp in [Vector3(-7.36,1.03,4.06),Vector3(-10.48,3.25,4.06),Vector3(-5.839,-3.21,3.15),Vector3(-9.8,-3.21,3.66)]:
            lamps.append(lot.world(lamp.x,lamp.y,lamp.z))
    for box in objects:
        var shape=AABB(Vector3(box[0],box[2],box[4]),Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4]))
        lot.solids.append(shape)
        lot.camera_boxes.append(shape.grow(camera_radius))
    var world_rect=lot.transform*lot.bounds
    for i in range(floori(world_rect.position.x*.125),floori(world_rect.end.x*.125)+1):
        for j in range(floori(world_rect.position.y*.125),floori(world_rect.end.y*.125)+1):
            var idx=i*256+j
            if not cells.has(idx):cells[idx]=[]
            cells[idx].append(lot)

func lot_for(pt:Vector2):
    if absf(pt.x)<5.:return null
    var group=cells.get(key(pt))
    if group!=null:
        for lot:Lot in group:
            var p=lot.inverse*pt
            if lot.bounds.has_point(p) and lot.contains(p,.22):return lot
    return null

func advance(at:Vector2,next:Vector2,level:int)->int:
    if at.y< -103.:return harbor.threshold(at,next,level)
    var lot=lot_for(at)
    if not lot or lot.diner:return level
    var p=lot.inverse*at
    var q=lot.inverse*next
    if minf(p.y,q.y)<4.249 or maxf(p.y,q.y)>4.951:return level
    if level==0 and p.x>=STAIR_TOP-.0001 and q.x<=STAIR_TOP:return 1
    if level==1 and p.x<=STAIR_TOP+.0001 and q.x>STAIR_TOP:return 0
    return level

func project(pt:Vector2,street_limit:Vector2,level=0)->Vector2:
    var best=street_limit
    var distance=pt.distance_squared_to(best) if level==0 else INF
    if distance==0.:return pt
    var group=cells.get(key(pt))
    if group==null:return best
    for lot:Lot in group:
        var p=lot.inverse*pt
        if not lot.bounds.has_point(p):continue
        for path in (lot.upper_paths if level==1 else lot.paths):
            var q=p.clamp(path.position,path.end)
            var d=p.distance_squared_to(q)
            if d==0.:return pt
            if d<distance:
                distance=d
                best=lot.transform*q
    return best

func entry_for(pt:Vector2)->Vector3:
    if pt.y<=-76.:return harbor.GATE
    var group=cells.get(key(pt))
    if group!=null:
        for lot:Lot in group:
            var p=lot.inverse*pt
            if not lot.bounds.has_point(p) or not lot.contains(p,0.):continue
            if lot.diner:
                if p.x>=0.:return entries[lot.first]
            elif p.x<=lot.bridge:
                return entries[lot.first+int(p.y< -1.)]
    return Vector3.INF

func ground(pt:Vector2,street_y:float,level=0)->float:
    if absf(pt.x)<5.:return street_y
    var group=cells.get(key(pt))
    if group!=null:
        for lot:Lot in group:
            var p=lot.inverse*pt
            if not lot.bounds.has_point(p) or not lot.contains(p,.22):continue
            if lot.bridge>0. and p.x>lot.bridge+1.:
                return lerpf(-3.029,-3.125,smoothstep(lot.bridge+1.,lot.bridge+1.19,p.x))
            return lot.base+lot.height(p,level)
    return street_y

func overhead(pt:Vector2,level=0)->float:
    if level==harbor.LAB:return -3. if pt.y> -106.45 else -2.60
    if pt.y<=-76.:return harbor.ceiling(pt)
    var group=cells.get(key(pt))
    if group!=null:
        for lot:Lot in group:
            var p=lot.inverse*pt
            if not lot.bounds.has_point(p) or not lot.contains(p,.0):continue
            # Test the leading edge of the head before crossing a low lintel.
            if not lot.diner and (level==1 or lot.stairs(p)):return lot.base+UPPER_CEILING
            var ceiling=lot.ceiling(p)
            ceiling=minf(ceiling,lot.ceiling(p+Vector2(.19,0.)))
            ceiling=minf(ceiling,lot.ceiling(p-Vector2(.19,0.)))
            return lot.base+ceiling
    return INF

func blocked(pos:Vector3,r:float,horizon:bool)->bool:
    if absf(pos.x)<5.:return false
    var pt=Vector2(pos.x,pos.z)
    var group=cells.get(key(pt))
    if group!=null:
        for lot:Lot in group:
            var p=lot.inverse*pt
            if not lot.bounds.has_point(p):continue
            if lot.intersects(p,pos.y-lot.base,r):return true
            if horizon and lot.contains(p,.22):horizon=false
    return horizon

func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,shade:float):
    st.set_color(Color(shade,shade,shade))
    for p in [a,c,b,a,d,c]:
        st.add_vertex(p)

func bridge(obj:Node3D,lot:Lot,y0:float,y1:float):
    if lot.bridge<=0.:return
    if concrete==null:
        concrete=StandardMaterial3D.new()
        concrete.albedo_color=Color("#d6c8b3")
        concrete.roughness=.92
        concrete.vertex_color_use_as_albedo=true
        concrete.cull_mode=BaseMaterial3D.CULL_DISABLED
    var st=SurfaceTool.new()
    st.begin(Mesh.PRIMITIVE_TRIANGLES)
    st.set_material(concrete)
    var count=ceili(lot.bridge/.52)
    var tiles=2 if y0> -1. else 4
    for i in count:
        var a=lot.bridge*i/count
        var b=lot.bridge*(i+1)/count
        for j in tiles:
            var lo=lerpf(y0,y1,float(j)/tiles)
            var hi=lerpf(y0,y1,float(j+1)/tiles)
            var v1=Vector3(a,lot.height(Vector2(a,lo)),-lo)
            var v2=Vector3(b,lot.height(Vector2(b,lo)),-lo)
            var v3=Vector3(b,lot.height(Vector2(b,hi)),-hi)
            var v4=Vector3(a,lot.height(Vector2(a,hi)),-hi)
            quad(st,v1,v2,v3,v4,.91+.022*((i*7+j)%5))
            if j==0:quad(st,v2,v1,v1+Vector3.DOWN*1.6,v2+Vector3.DOWN*1.6,.65)
            if j==tiles-1:quad(st,v4,v3,v3+Vector3.DOWN*1.6,v4+Vector3.DOWN*1.6,.65)
            if i==count-1:quad(st,v3,v2,v2+Vector3.DOWN*.20,v3+Vector3.DOWN*.20,.65)
    st.generate_normals()
    var instance=MeshInstance3D.new()
    instance.name="Walkway" if y0> -1. else "Driveway"
    instance.mesh=st.commit()
    obj.add_child(instance)
