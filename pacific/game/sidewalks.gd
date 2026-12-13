extends RefCounted
## Exterior public paths. Extents are player-centre coordinates, in metres.
## Movement and the route graph use the same strips, including the two
## aisles on the raised terraces beside the quay.
const STREET=Rect2(-7.84,-62.14,16.16,96.14)
const AVENUE=Rect2(-52.,-35.67,104.,11.34)
const LOOKOUT=Rect2(-9.92,-71.22,19.84,9.09)
const SEAFRONT=Rect2(-11.28,-75.26,22.56,4.05)
const LANES=[STREET,AVENUE,LOOKOUT,SEAFRONT]
const PARKING=Transform2D(Vector2(.9961947,.08715574),Vector2(-.08715574,.9961947),Vector2(6.91,-18.18))
const TRUCK=Rect2(-1.16,-2.51,2.32,5.02)
var bins={}

func _init(posts:Array):
    # Each post needs at most four bins. The view and movement probes
    # never have to scan the entire district's trees and signal heads.
    for post:Vector4 in posts:
        for i in range(floori((post.x-1.)*.125),floori((post.x+1.)*.125)+1):
            for j in range(floori((post.y-1.)*.125),floori((post.y+1.)*.125)+1):
                var cell=i*256+j
                if not bins.has(cell):bins[cell]=[]
                bins[cell].append(post)

func project(pt:Vector2)->Vector2:
    var closest=pt.clamp(STREET.position,STREET.end)
    if pt==closest:return pt
    if pt.y< -60.4:
        # The benches leave no body-width strip between their backs and
        # the handrail. The wider turn at the bottom leads to the pier.
        var lookout=pt.clamp(LOOKOUT.position,LOOKOUT.end)
        var quay=pt.clamp(SEAFRONT.position,SEAFRONT.end)
        if pt.distance_squared_to(lookout)<pt.distance_squared_to(closest):closest=lookout
        if pt.distance_squared_to(quay)<pt.distance_squared_to(closest):closest=quay
    else:
        var across=pt.clamp(AVENUE.position,AVENUE.end)
        if pt.distance_squared_to(across)<pt.distance_squared_to(closest):closest=across
    return closest

func terrace(pt:Vector2,floor_y:float)->float:
    var x=absf(pt.x)
    var s=-pt.y
    if x<8.48 or s<61.92 or s>71.83:return floor_y
    # Each platform is level. Rise smoothly over the exposed half-step
    # from the street side, and over the two risers between platforms.
    var h=-.125*(63.55-10.)+.385
    for edge in [65.12,68.26,71.40]:
        h-=.19625*(smoothstep(edge-.10,edge+.10,s)+smoothstep(edge+.14,edge+.34,s))
    var step=smoothstep(8.48,9.19,x)*smoothstep(61.92,62.15,s)
    return lerpf(floor_y,h,step*(1.-smoothstep(71.59,71.83,s)))

func van_limit(p:Vector2)->Vector2:
    var local=p*PARKING
    var nearest=local.clamp(TRUCK.position,TRUCK.end)
    var away=local-nearest
    if away.length_squared()>=.16:return p
    if away==Vector2.ZERO:
        # Recover positions inside the vehicle on respawn or teleport.
        var d=TRUCK.end-local.abs()
        var axis=0 if d.x<=d.y else 1
        local[axis]=(TRUCK.end[axis]+.4)*(-1. if local[axis]<0. else 1.)
    else:local=nearest+away.normalized()*.4
    return PARKING*local

func coastal_solid(v:Vector2,h:float,r:float)->bool:
    var x=absf(v.x)
    var s=-v.y
    if x<8.-r or s<61.45-r or s>76.37+r:return false
    var floor_y=-.125*(s-10.)+.154
    if s>=62. and s<71.43:
        var center=63.55+3.14*clampi(floori((s-61.98)/3.14),0,2)
        var platform=-.125*(center-10.)+.385
        if x>9.11-r and h<platform+r:return true
        if x>11.62-r and x<12.04+r and h<platform+1.14+r:return true
        if absf(center-66.69)>1. and absf(x-10.62)<.388+r and absf(s-center)<1.02+r:
            return h<platform+.98+r
    if absf(x-11.83)<.17+r and h<floor_y+.81+r:return true
    if absf(s-61.63)<.17+r and h<floor_y+.81+r:return true
    return absf(s-76.)<.08+r and h< -6.92+r
