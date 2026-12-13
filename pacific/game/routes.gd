extends RefCounted
## Static floor-space cache shared by the district's runners. Coordinates are
## Godot (x,z) metres. Call setup once after registering the lots and containers.
const STEP := 0.25
const PAD := 0.055
const EPS := 0.00005
const District=preload("res://interiors.gd")
const Paving=preload("res://sidewalks.gd")
const MAIN=Paving.STREET
const CROSS=Paving.AVENUE
# Centreline of the stair, landing and upstairs aisle in the lot's own axes.
# Upstairs destinations share this short path even in mirrored houses.
const AISLE=[Vector2(-6.46,4.57),Vector2(-11.22,4.57),Vector2(-11.91,4.57),
    Vector2(-11.91,2.36),Vector2(-7.56,2.36),Vector2(-7.52,1.66)]
var grid := AStarGrid2D.new()
var floors: Array[Rect2] = []
var zones := {}
var circles := PackedVector3Array()
var pickups := PackedVector2Array()
var vehicle: Rect2
var lab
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
    floors.assign(Paving.LANES)
    floors.append_array(hero.interiors.harbor.lanes)
    circles.clear()
    pickups.clear()
    for i in hero.cases.size():
        if hero.interiors.case_levels[i]==0:pickups.append(hero.cases[i])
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
    lab=get_script().new()
    lab._hero=hero
    lab.floors.assign(hero.interiors.harbor.lab_paths)
    for i in hero.cases.size():
        if hero.interiors.case_levels[i]==hero.interiors.harbor.LAB:lab.pickups.append(hero.cases[i])
    lab._bake(lab.floors[0])
    for p in lab.pickups:lab._obstacle(p,hero.CASE_RADIUS+hero.PLAYER_RADIUS)
    _bake(MAIN.merge(CROSS))
    for pole in hero.POSTS:
        _obstacle(Vector2(pole.x,pole.y),pole.z+hero.PLAYER_RADIUS)
    for p in pickups:_obstacle(p,hero.CASE_RADIUS+hero.PLAYER_RADIUS)
    _park(hero)

func _bake(bounds:Rect2):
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

func _park(_pilot):
    vehicle=Paving.TRUCK
    # The pickup is yawed five degrees. Mask only the tiles inside its
    # swept footprint, then reuse the same local box for shortcuts.
    var parked=Paving.PARKING*vehicle.grow(.4+PAD)
    for i in range(floori(parked.position.x/STEP),ceili(parked.end.x/STEP)+1):
        for j in range(floori(parked.position.y/STEP),ceili(parked.end.y/STEP)+1):
            var sample=Vector2(i,j)*STEP*Paving.PARKING
            if sample.distance_squared_to(sample.clamp(vehicle.position,vehicle.end))<(.4+PAD)**2:
                grid.set_point_solid(Vector2i(i,j),true)
    for x in [vehicle.position.x,vehicle.end.x]:
        for y in [vehicle.position.y,vehicle.end.y]:
            _obstacle(Paving.PARKING*Vector2(x,y),.4)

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
    if hi.x>5. and lo.x<9. and hi.y> -21.4 and lo.y< -15.:
        var local=p*Paving.PARKING
        var span=q*Paving.PARKING-local
        if _overlaps(local,span,vehicle.grow_individual(.39998,0.,.39998,0.)):return false
        if _overlaps(local,span,vehicle.grow_individual(0.,.39998,0.,.39998)):return false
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
    return _hero.clamp_obstacles(goal,0)

func _remember(key: Vector4, points: PackedVector2Array):
    if _routes.has(key):return
    if _order.size()<CACHE_SIZE:
        _order.append(key)
    else:
        _routes.erase(_order[_cursor])
        _order[_cursor]=key
        _cursor=(_cursor+1)%CACHE_SIZE
    _routes[key]=points.duplicate()

func _ground_path(start:Vector2,goal:Vector2) -> PackedVector2Array:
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

func _stair_lot(point:Vector2,level:int):
    var lot=_hero.interiors.lot_for(point)
    if not lot or lot.diner:return null
    if level==1:return lot
    var p:Vector2=lot.inverse*point
    return lot if p.x< -6.80 and p.y>=4.19 and p.y<=4.96 else null

func _upper_clear(lot,a:Vector2,b:Vector2)->bool:
    # Test the short connector from a free point to the upstairs aisle.
    # The upper case occupies only this floor and never masks a downstairs tile.
    var c:Vector2=lot.inverse*_hero.cases[lot.upper_case]
    var nearest=Geometry2D.get_closest_point_to_segment(c,a,b) if a!=b else a
    if nearest.distance_to(c)<_hero.PLAYER_RADIUS+_hero.CASE_RADIUS-.001:return false
    var n=maxi(1,ceili(a.distance_to(b)/.09))
    for i in n+1:
        var point=a.lerp(b,float(i)/n)
        var valid=false
        for box:Rect2 in lot.upper_paths:
            if box.grow(.0001).has_point(point):
                valid=true
                break
        if not valid:return false
    return true

func clear_step(a:Vector2,b:Vector2,level:int)->bool:
    if level==2:return lab.clear_segment(a,b)
    if level==0:return clear_segment(a,b)
    var lot=_hero.interiors.lot_for(a)
    return lot!=null and _upper_clear(lot,lot.inverse*a,lot.inverse*b)

func _climb(lot,point:Vector2,level:int)->PackedVector2Array:
    var result=PackedVector2Array([lot.transform*AISLE[0]])
    if level==0:
        result.append(point)
        return result
    var local:Vector2=lot.inverse*point
    if point.distance_squared_to(_hero.cases[lot.upper_case])<.0001:
        local=AISLE.back()
    # Join at the nearest reachable segment. Interruption on the landing
    # must not send a runner back around the upstairs furniture.
    var seg=1
    var join:Vector2=AISLE[1]
    var best=INF
    for i in range(1,AISLE.size()-1):
        var q=Geometry2D.get_closest_point_to_segment(local,AISLE[i],AISLE[i+1])
        var d=local.distance_squared_to(q)
        if d<best and _upper_clear(lot,local,q):
            seg=i
            join=q
            best=d
    for i in range(1,seg+1):result.append(lot.transform*AISLE[i])
    if not join.is_equal_approx(AISLE[seg]):result.append(lot.transform*join)
    if best<INF and not join.is_equal_approx(local):result.append(lot.transform*local)
    return result

func path(start:Vector2,goal:Vector2,from_level:int=0,to_level:int=0)->PackedVector2Array:
    if from_level==2 or to_level==2:
        if from_level==to_level:return lab._ground_path(start,goal)
        var threshold:Vector2=_hero.interiors.harbor.LAB_DOOR
        var path_in:PackedVector2Array=lab._ground_path(start,threshold) if from_level==2 else path(start,threshold,from_level,0)
        if path_in.is_empty() and start.distance_to(threshold)>.15:return path_in
        path_in.append_array(lab._ground_path(threshold,goal) if to_level==2 else path(threshold,goal,0,to_level))
        return path_in
    var src=_stair_lot(start,from_level)
    var dst=_stair_lot(goal,to_level)
    if not src and not dst:return _ground_path(start,goal)
    var down=_climb(src,start,from_level) if src else PackedVector2Array([start])
    var up=_climb(dst,goal,to_level) if dst else PackedVector2Array([goal])
    var result=PackedVector2Array()
    if src and src==dst:
        if from_level==to_level and (from_level==0 or clear_step(start,goal,1)):
            result.append(goal)
            return result
        if from_level==0:return up.slice(1)
        if to_level==0:
            for i in range(down.size()-2,0,-1):result.append(down[i])
            result.append(goal)
            return result
        # Trim the common approach, retaining the shared corner.
        var shared=0
        while shared+1<mini(down.size(),up.size()) and down[shared+1].is_equal_approx(up[shared+1]):
            shared+=1
        for i in range(down.size()-2,shared-1,-1):result.append(down[i])
        for i in range(shared+1,up.size()):result.append(up[i])
        return result
    for i in range(down.size()-2,-1,-1):result.append(down[i])
    var street=_ground_path(down[0],up[0])
    if dst and street.is_empty() and down[0].distance_squared_to(up[0])>.035:
        return result
    result.append_array(street)
    for i in range(1,up.size()):result.append(up[i])
    return result
