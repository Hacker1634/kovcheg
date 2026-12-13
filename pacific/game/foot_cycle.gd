extends Resource
## Four phase-aligned motion clips, two feet and the pelvis in each.
## See source/footwork_bake.gd. Shared by all actors, including rivals.
@export var keys:PackedVector4Array
const COUNT=64
const FORWARD=0
const BACKWARD=1
const LEFT=2
const RIGHT=3

func read(clip:int,track:int,phase:float)->Vector4:
    var start=(clip*3+track)*COUNT
    var u=phase*COUNT
    var i=floori(u)
    return keys[start+i%COUNT].lerp(keys[start+(i+1)%COUNT],u-i)

func sample_at(axis:Vector2,track:int,phase:float)->Vector4:
    var vertical=BACKWARD if axis.y>0. else FORWARD
    var side=RIGHT if axis.x>0. else LEFT
    return read(vertical,track,phase).lerp(read(side,track,phase),axis.x*axis.x)
