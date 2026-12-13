extends RefCounted
## Foot headings live in world space while the camera turns on a stationary actor.
## One foot is the pivot. The other steps around it, then the pivot catches up.
var yaw=[0.,0.]
var offset=Vector2.ZERO
var lift=Vector2.ZERO
var waist=0.
var active=-1
var last=-1
var from_yaw=0.
var progress=0.
var duration=.16
var loaded=false
var planted=false
var moving=false

func reset():
    loaded=false
    moving=false
    planted=false
    active=-1
    last=-1
    waist=0.
    offset=Vector2.ZERO
    lift=Vector2.ZERO

func update(dt:float,heading:float,goal:float,locked:bool,travel:float,jumping:bool):
    planted=false
    if not loaded or dt<=0. or travel>.4 or jumping or (not locked and not moving):
        reset()
        yaw.fill(heading)
        loaded=true
        return
    var error=Vector2(angle_difference(heading,yaw[0]),angle_difference(heading,yaw[1]))
    var gap=maxf(absf(error.x),absf(error.y))
    if active<0 and gap>(.059 if last>=0 else .22):
        var first=0 if error.x<0. else 1
        if absf(absf(error.x)-absf(error.y))>.025:first=0 if absf(error.x)>absf(error.y) else 1
        active=first
        last=active
        from_yaw=yaw[active]
        var sweep=absf(angle_difference(from_yaw,goal))
        # Select a duration on the same step grid at 30 and 60 Hz.
        duration=(5.-roundf(smoothstep(.22,1.15,sweep))-roundf(smoothstep(1.69,2.60,sweep)))/30.
        progress=0.
    lift=Vector2.ZERO
    if active>=0:
        progress=minf(1.,progress+dt/duration)
        if progress>.9999:progress=1.
        # Re-evaluate the endpoint so reversing a swipe does not commit the
        # foot to a stale angle. The turn never changes camera or player input.
        var dest=heading
        if locked:
            dest+=clampf(angle_difference(heading,goal),-.31,.31)*(1.-progress)
        var requested=lerp_angle(from_yaw,dest,smoothstep(.0,.94,progress))
        yaw[active]=rotate_toward(yaw[active],requested,19.5*dt)
        if absf(angle_difference(yaw[active],requested))>.03:progress=minf(progress,.77)
        var sweep=minf(1.,absf(angle_difference(from_yaw,dest))/.88)
        lift[active]=sin(progress*PI)*(.041+.044*sweep)
        if progress>=1.:
            planted=true
            active=-1
    elif gap<.06:last=-1
    for side in 2:
        # Keep a rolling toe pivot on fast swipes. Never twist a leg past
        # the body when the camera rotates by half a turn in a few frames.
        var d=clampf(angle_difference(heading,yaw[side]),-.97,.97)
        yaw[side]=heading+d
        if not locked and active<0:
            d=move_toward(d,0.,dt*1.65)
            yaw[side]=heading+d
        offset[side]=d
    moving=active>=0 or maxf(absf(offset.x),absf(offset.y))>.002
    waist=clampf((offset.x+offset.y)*.408,-.59,.59)
