extends RefCounted
## Static floor-space cache shared by the district's runners. Coordinates are
## Godot (x,z) metres. Call setup once after registering the lots and containers.
const STEP := 0.25
const PAD := 0.055
const EPS := 0.00005
const MAIN := Rect2(-7.01, -55., 14.04, 65.)
const CROSS := Rect2(-35., -34.6, 70., 9.2)
var grid := AStarGrid2D.new()
var floors: Array[Rect2] = []
var zones := {}
var circles := PackedVector3Array()
var pickups := PackedVector2Array()
var vehicle: Rect2
var _hero
var _routes := {}
var _order: Array[Vector4] = []
var _cursor := 0
const CACHE_SIZE := 256

func _id(p: Vector2) -> Vector2i:
    return Vector2i((p / STEP).round())

func _fill(box: Rect2, blocked: bool):
    var lo := Vector2i((box.position / STEP).ceil())
    var hi := Vector2i((box.end / STEP).floor())
    if lo.x <= hi.x and lo.y <= hi.y:
        grid.fill_solid_region(Rect2i(lo, hi-lo+Vector2i.ONE), blocked)

func _obstacle(p: Vector2, radius: float):
    circles.append(Vector3(p.x,p.y,radius))
    var r := radius + PAD
    for row in range(ceili((p.y-r)/STEP), floori((p.y+r)/STEP)+1):
        var dy := row*STEP-p.y
        var half := sqrt(maxf(0.,r*r-dy*dy))
        var x := ceili((p.x-half)/STEP)
        var width := floori((p.x+half)/STEP)-x+1
        if width>0:
            grid.fill_solid_region(Rect2i(x,row,width,1),true)

func setup(hero):
    _hero = hero
    _routes.clear()
    _order.clear()
    _cursor=0
    floors.assign([MAIN,CROSS])
    circles.clear()
    pickups = PackedVector2Array(hero.cases)
    var seen := {}
    for group in hero.interiors.cells.values():
        for lot in group:
            if seen.has(lot):continue
            seen[lot]=true
            for box: Rect2 in lot.paths:
                # The lot transforms are signed permutations, including mirrors.
                box = box.intersection(lot.bounds)
                if not box.has_area():continue
                var a: Vector2 = lot.transform * box.position
                var b: Vector2 = lot.transform * box.end
                floors.append(Rect2(a.min(b), (a-b).abs()))
    var bounds := MAIN.merge(CROSS)
    for box in floors:bounds=bounds.merge(box)
    var lo := Vector2i((bounds.position / STEP).floor()) - Vector2i.ONE
    var hi := Vector2i((bounds.end / STEP).ceil()) + Vector2i.ONE
    grid.region = Rect2i(lo,hi-lo+Vector2i.ONE)
    grid.cell_size = Vector2.ONE * STEP
    grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
    grid.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
    grid.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
    grid.jumping_enabled = false
    grid.update()
    grid.fill_solid_region(grid.region,true)
    zones.clear()
    for box in floors:
        _fill(box,false)
        for i in range(floori((box.position.x-.001)*.125),floori((box.end.x+.001)*.125)+1):
            for j in range(floori((box.position.y-.001)*.125),floori((box.end.y+.001)*.125)+1):
                var key:=i*256+j
                if not zones.has(key):zones[key]=[]
                zones[key].append(box)
    for pole in hero.POSTS:
        _obstacle(Vector2(pole.x,pole.y),pole.z+hero.PLAYER_RADIUS)
    for p in pickups:_obstacle(p,hero.CASE_RADIUS+hero.PLAYER_RADIUS)
    vehicle=hero.TRUCK
    _fill(vehicle.grow(.4+PAD),true)
    for x in [vehicle.position.x,vehicle.end.x]:
        for y in [vehicle.position.y,vehicle.end.y]:
            _obstacle(Vector2(x,y),.4)

func _overlaps(p:Vector2, d:Vector2, box:Rect2) -> bool:
    var lo := 0.
    var hi := 1.
    for i in 2:
        if absf(d[i])<EPS:
            if p[i]<box.position[i] or p[i]>box.end[i]:return false
        else:
            var a:float=(box.position[i]-p[i])/d[i]
            var b:float=(box.end[i]-p[i])/d[i]
            lo=maxf(lo,minf(a,b))
            hi=minf(hi,maxf(a,b))
    return lo<=hi

func _covered(p:Vector2,q:Vector2) -> bool:
    # March from one exact player-centre rectangle to the next. A thin gap
    # (or a diagonal shortcut across a jamb) must not disappear in sampling.
    if MAIN.has_point(p) and MAIN.has_point(q):return true
    if CROSS.has_point(p) and CROSS.has_point(q):return true
    var d:=q-p
    var cursor:=0.
    for _pass in floors.size():
        var point:=p+cursor*d
        var reach:=cursor
        var group=zones.get(floori(point.x*.125)*256+floori(point.y*.125))
        if group==null:return false
        for box:Rect2 in group:
            if point.x<box.position.x-EPS or point.x>box.end.x+EPS:continue
            if point.y<box.position.y-EPS or point.y>box.end.y+EPS:continue
            var end:=1.
            if d.x>EPS:end=minf(end,(box.end.x-p.x)/d.x)
            elif d.x< -EPS:end=minf(end,(box.position.x-p.x)/d.x)
            if d.y>EPS:end=minf(end,(box.end.y-p.y)/d.y)
            elif d.y< -EPS:end=minf(end,(box.position.y-p.y)/d.y)
            if end>=.999999:return true
            reach=maxf(end,reach)
        if reach<=cursor:return false
        cursor=reach
    return false

func clear_segment(p: Vector2, q: Vector2) -> bool:
    var d:=q-p
    var denom:=maxf(d.length_squared(),.000000001)
    var lo:=p.min(q)-Vector2.ONE
    var hi:=p.max(q)+Vector2.ONE
    for c in circles:
        if c.x<lo.x or c.x>hi.x or c.y<lo.y or c.y>hi.y:continue
        var offset:=Vector2(c.x,c.y)-p
        var u:=clampf(offset.dot(d)/denom,0.,1.)
        if (offset-d*u).length_squared()<c.z*c.z-EPS:return false
    if maxf(p.x,q.x)>vehicle.position.x-.4 and minf(p.x,q.x)<vehicle.end.x+.4:
        if _overlaps(p,d,vehicle.grow_individual(.39998,0.,.39998,0.)):return false
        if _overlaps(p,d,vehicle.grow_individual(0.,.39998,0.,.39998)):return false
    return _covered(p,q)

func _snap(p:Vector2) -> Vector2i:
    var center:=_id(p)
    var best:=Vector2i.MAX
    var shortest:=INF
    for radius in 5:
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                if maxi(absi(i),absi(j))!=radius:continue
                var cell:=center+Vector2i(i,j)
                if not grid.region.has_point(cell) or grid.is_point_solid(cell):continue
                var q:=Vector2(cell)*STEP
                var delta:=p.distance_squared_to(q)
                if delta<shortest and clear_segment(p,q):
                    shortest=delta
                    best=cell
        if best!=Vector2i.MAX:return best
    return best

func _approach(start:Vector2,goal:Vector2) -> Vector2:
    for c in pickups:
        if goal.distance_squared_to(c)>.0001:continue
        var entry:Vector3=_hero.interiors.entry_for(c)
        var dir:=c.direction_to(start if entry==Vector3.INF else Vector2(entry.x,entry.z))
        if dir==Vector2.ZERO:dir=Vector2.RIGHT
        for i in 17:
            var turn:=ceilf(i*.5)*PI/8.*(1. if i%2 else -1.)
            var p:=c+dir.rotated(turn)*1.20
            if _hero.interiors.entry_for(p)==entry and clear_segment(p,p):return p
    if clear_segment(goal,goal):return goal
    return _hero.clamp_obstacles(goal)

func _remember(key: Vector4, points: PackedVector2Array):
    if _routes.has(key):return
    if _order.size()<CACHE_SIZE:
        _order.append(key)
    else:
        _routes.erase(_order[_cursor])
        _order[_cursor]=key
        _cursor=(_cursor+1)%CACHE_SIZE
    _routes[key]=points.duplicate()

func path(start:Vector2,goal:Vector2) -> PackedVector2Array:
    var key:=Vector4(start.x,start.y,goal.x,goal.y)
    if _routes.has(key):return _routes[key].duplicate()
    var result:=PackedVector2Array()
    var end_point:=_approach(start,goal)
    if start.is_equal_approx(end_point):return result
    if clear_segment(start,end_point):
        result.append(end_point)
        return result
    var a:=_snap(start)
    var b:=_snap(end_point)
    if a==Vector2i.MAX or b==Vector2i.MAX:return result
    var raw:=grid.get_point_path(a,b,true)
    if raw.is_empty():return result
    if clear_segment(raw[-1],end_point):raw.append(end_point)
    # Pull the path taut using the actual collision geometry, not only tile IDs.
    var anchor:=start
    var i:=0
    while i<raw.size():
        var k:=i-1
        var hi:=raw.size()
        while hi-k>1:
            var test:=(hi+k)>>1
            if clear_segment(anchor,raw[test]):k=test
            else:hi=test
        if k<i:break
        if anchor.distance_squared_to(raw[k])>.0000001:result.append(raw[k])
        anchor=raw[k]
        i=k+1
    if not result.is_empty() and result[-1].is_equal_approx(end_point):
        _remember(key,result)
        var back:=result.duplicate()
        back.resize(back.size()-1)
        back.reverse()
        back.append(start)
        _remember(Vector4(end_point.x,end_point.y,start.x,start.y),back)
    return result
