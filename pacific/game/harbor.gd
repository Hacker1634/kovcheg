extends RefCounted
## The stepped ship is a height field. Each walkable footprint is also a
## polygon in the shared navigation graph. All local measurements use +s to sea.
const QUAY=-8.25
const MAIN=-5.85
const WALK=-2.25
const HELM=1.35
const GATE=Vector3(0.,QUAY,-76.)
const HULL=[Vector2(-40,6),Vector2(-38,9),Vector2(-34,11),Vector2(-28,12),
    Vector2(24,12),Vector2(30,11.3),Vector2(36,9.3),Vector2(42,6),Vector2(46,2),Vector2(47,.2)]
const STORES=[Vector2(-4,-84),Vector2(-27,-94),Vector2(27,-94),
    Vector2(-34,-114),Vector2(34,-114),Vector2(0,-124),
    Vector2(10,-114),Vector2(0,-120.55),Vector2(0,-111)]
var lanes:Array[Rect2]=[]
var solids:Array[AABB]=[]
var cells={}
var first=-1
const LAB=2
const LAB_DOOR=Vector2(0.,-104.88)
const LAB_SILL=-105.35
const LAB_FLOOR=-5.838
var lab_paths:Array[Rect2]=[]
var lab_entrance=Rect2(-1.04,-106.82,2.08,1.97)

func lab_limit(p:Vector2):
    var limit=p.clamp(lab_entrance.position,lab_entrance.end)
    var d=limit.distance_squared_to(p)
    for lane in lab_paths:
        var q=p.clamp(lane.position,lane.end)
        var cost=q.distance_squared_to(p)
        if cost<.0000000001:return p
        if cost<d:
            d=cost
            limit=q
    return limit

func threshold(p:Vector2,q:Vector2,level:int)->int:
    if absf(p.x)>1.05 or absf(q.x)>1.05:return level
    if level==LAB and p.y<=LAB_SILL and q.y>LAB_SILL:return 0
    if level==0 and p.y>LAB_SILL and q.y<=LAB_SILL:return LAB
    return level

func rect(a,b,c,d):
    if b>a and d>c:lanes.append(Rect2(a,-d,b-a,d-c))

func slab(a,b,c,d,lo,hi):
    solids.append(AABB(Vector3(a,lo,-d),Vector3(b-a,hi-lo,d-c)))

func exclude(a,b,c,d):
    var keep=lanes
    lanes=[]
    for box:Rect2 in keep:
        var x0=box.position.x
        var x1=box.end.x
        var s0=-box.end.y
        var s1=-box.position.y
        if x1<=a or x0>=b or s1<=c or s0>=d:
            lanes.append(box)
            continue
        rect(x0,a,s0,s1)
        rect(b,x1,s0,s1)
        rect(maxf(x0,a),minf(x1,b),s0,c)
        rect(maxf(x0,a),minf(x1,b),d,s1)

func crate(a,b,c,d,base,h):
    slab(a,b,c,d,base,base+h)
    exclude(a-.39,b+.39,c-.39,d+.39)

func _init():
    rect(-5.3,5.3,75.26,76.)
    rect(-5.33,5.33,76.,90.65)
    rect(-30.34,30.34,90.65,97.35)
    slab(-5.98,5.98,76.32,77.5,QUAY+5.,QUAY+6.5)
    for side in [-1,1]:
        rect(18.*side-1.42,18.*side+1.42,97.35,102.7)
        crate(5.35*side-.6,5.35*side+.6,76.3,77.5,QUAY,6.4)
        crate(10*side-2.,10*side+2.,90.2,92.,QUAY,1.9)
        crate(23.5*side-1.5,23.5*side+1.5,96.,97.85,QUAY,1.65)
    crate(3.7,5.8,82.,86.,QUAY,1.9)
    # Inscribed bands following each change of curvature in the hull.
    for i in HULL.size()-1:
        var a:Vector2=HULL[i]
        var b:Vector2=HULL[i+1]
        var n=maxi(1,ceili(absf(b.y-a.y)*2.))
        for j in n:
            var u=a.lerp(b,float(j)/n)
            var v=a.lerp(b,float(j+1)/n)
            var r=minf(u.y,v.y)-.7
            if r>.55:rect(maxf(-39.25,u.x),v.x,114.-r,114.+r)
    crate(-33.,-24.,105.5,108.5,MAIN,3.8)
    crate(-29.,-24.,118.,121.,MAIN,2.4)
    crate(23.,27.,106.,109.,MAIN,1.35)
    crate(27.,31.,118.,120.,MAIN,1.6)
    # Each stair meets its landings end-on. Closed strips between the
    # decks prevent a fast diagonal move from hopping a storey.
    exclude(-13.52,13.52,105.45,122.55)
    exclude(-19.42,19.42,111.83,116.17)
    # The seed bank occupies its own layer under the promenade.
    slab(-13.,13.,106.,122.,-2.60,WALK)
    slab(-13.,-9.87,106.,122.,MAIN,-2.60)
    slab(9.87,13.,106.,122.,MAIN,-2.60)
    slab(-10.,10.,120.92,122.,MAIN,-2.60)
    for side in [-1,1]:
        slab(side*5.75-4.25,side*5.75+4.25,105.86,106.17,MAIN,-2.60)
    slab(-1.53,1.53,105.86,106.18,MAIN+2.85,-2.60)
    crate(-1.5,1.5,122.,122.35,MAIN,2.65)
    rect(-12.5,12.5,106.52,121.48)
    for side in [-1,1]:
        rect(side*15.96-3.54,side*15.96+3.54,112.68,115.32)
    exclude(-7.6,7.6,108.37,119.63)
    exclude(-12.,-7.,111.98,116.02)
    slab(-7.,7.,109.,119.,WALK,HELM)
    rect(-12.,-6.46,112.84,115.16)
    rect(-6.48,6.43,109.55,118.45)
    # Wheelhouse windows surround a clear, open aft doorway.
    crate(-4.61,-4.39,109.,112.4,HELM,3.44)
    crate(-4.61,-4.39,115.6,119.,HELM,3.44)
    crate(4.25,6.55,111.25,116.75,HELM,1.48)
    crate(-3.8,.6,118.1,118.9,HELM,1.02)
    slab(-4.62,-4.38,112.4,115.6,4.25,4.8)
    slab(-4.57,7.,109.,119.,4.8,5.2)
    slab(-4.5,7.,109.,109.14,HELM,4.8)
    slab(-4.5,7.,118.86,119.,HELM,4.8)
    slab(6.84,7.,109.,119.,HELM,4.8)
    var deck=lanes
    lanes=[]
    rect(-9.41,9.41,106.6,120.4)
    for side in [-1,1]:
        crate(side*5.875-2.325,side*5.875+2.325,108.35,110.35,LAB_FLOOR,2.4)
        crate(side*5.875-2.325,side*5.875+2.325,117.65,119.65,LAB_FLOOR,2.76)
        crate(side*2.1-.7,side*2.1+.7,117.4,120.9,LAB_FLOOR,2.95)
    crate(-1.4,1.4,119.64,120.9,LAB_FLOOR,2.95)
    slab(-1.4,1.4,117.4,119.64,LAB_FLOOR+2.35,LAB_FLOOR+2.95)
    # Inscribe the central tree bed with narrow bands so the player can
    # walk around the planter instead of hitting an invisible square.
    for i in range(-9,9):
        var x=i*.25
        var span=sqrt(2.25*2.25-minf(x*x,(x+.25)*(x+.25)))
        exclude(x,x+.25,114.4-span,114.4+span)
    slab(-1.56,1.56,112.84,115.96,LAB_FLOOR,-2.6)
    lab_paths=lanes
    lab_paths.append(lab_entrance)
    lanes=deck
    for lane in lanes:
        var span=lane.grow(1.3)
        for x in range(floori(span.position.x/8.),floori(span.end.x/8.)+1):
            for z in range(floori(span.position.y/8.),floori(span.end.y/8.)+1):
                var idx=x*256+z
                if not cells.has(idx):cells[idx]=[]
                cells[idx].append(lane)

func install(interiors):
    first=interiors.cases.size()
    for p:Vector2 in STORES:
        interiors.cases.append(Vector3(p.x,height(p),p.y))
        interiors.case_yaws.append(90. if p.x<0. else (-90. if p.x>0. else 0.))
        interiors.case_levels.append(0)
    for x in [-8.,8.]:
        interiors.cases.append(Vector3(x,LAB_FLOOR,-113.))
        interiors.case_yaws.append(-90.*signf(x))
        interiors.case_levels.append(LAB)
    for x in [-5.,0.,5.]:
        interiors.lamps.append(Vector3(x,-3.23,-112.72))

func project(p:Vector2,limit:Vector2)->Vector2:
    var choices=cells.get(floori(p.x*.125)*256+floori(p.y*.125),lanes)
    var distance=p.distance_squared_to(limit)
    for box:Rect2 in choices:
        var q=p.clamp(box.position,box.end)
        var d=p.distance_squared_to(q)
        if d<.0000000001:return p
        if d<distance:
            distance=d
            limit=q
    return limit

func height(p:Vector2)->float:
    var s=-p.y
    if s<=76.:return -.125*(s-10.)+.154*smoothstep(4.895,5.2,absf(p.x))*(1.-smoothstep(74.5,76.,s))
    if s<102.:return QUAY+.6*maxf(0.,s-98.)
    var x=absf(p.x)
    var w=absf(s-114.)
    if w<1.8 and x>=13. and x<=19.:return MAIN+.6*(19.-x)
    if w>8. or x>13.:return MAIN
    if w<1.6 and p.x< -7.:return WALK+.72*maxf(0.,p.x+12.)
    if w>5. or x>7.:return WALK
    return HELM

func ceiling(p:Vector2)->float:
    if p.x< -4.8 or p.x>7. or absf(p.y+114.)>5.:return INF
    return 4.25 if p.x< -4.2 else 4.8

func blocked(p:Vector3,r:float)->bool:
    for box in solids:
        if p.x<box.position.x-r or p.x>box.end.x+r:continue
        if p.z<box.position.z-r or p.z>box.end.z+r:continue
        if p.y>box.position.y-r and p.y<box.end.y+r:return true
    if absf(p.x)<10. and p.z< -105.3 and p.z> -121. and p.y< -2.6:return p.y<LAB_FLOOR+r
    if p.z<=-102. and p.z>=-126. and absf(p.z+114.)<1.8 and absf(p.x)<19.:
        return p.y<height(Vector2(p.x,p.z))+r
    if p.z< -102. and p.z> -126. and p.x>=-39. and p.x<=45.:return p.y<MAIN+r
    return false
