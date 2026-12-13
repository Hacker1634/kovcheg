extends RefCounted
## Layer the upper-body clips over the current stride after the carry pass.
const LIB=preload("res://art/melee.res")
const HIT_PHASE=.46
const END_BLEND=.72
const REST_DELAY=.68
const FOLD=[[.94,1.43,.88],[1.013,1.54,.87],[1.029,1.49,.91],[1.122,1.42,.83],[.57,.79,.38]]
var queued=false
var linked=false
var rest=0.
var previous_pose=[]
var cue_played=false
var g
var a
var actor
var active:bool=false
var elapsed=0.
var index=0
var hit=false
var clips:Array[Animation]=[]
var joints=PackedInt32Array()
var socket=Transform3D.IDENTITY
var stowed=false
var docked=false

func setup(game):
    g=game
    a=g.arena
    actor=g.hero.actor
    clips=[LIB.get_animation("Punch_Jab"),LIB.get_animation("Punch_Cross"),LIB.get_animation("Punch_Arc")]
    joints.clear()
    for i in clips[0].get_track_count():
        var bone=clips[0].track_get_path(i).get_subname(0)
        joints.append(actor.rig.find_bone(bone))

func reset():
    if stowed:a.holder.global_transform=socket
    stowed=false
    docked=false
    active=false
    queued=false
    linked=false
    rest=0.
    index=0
    hit=false
    elapsed=0.

func swing()->void:
    if not g or g.done() or g.hero.trial or g.windows.vaulting:return
    if not g.hud.visible or g.hud.bag.opened or not g.hero.follow_on:return
    if active:
        if elapsed>=clips[index].length*.24 and elapsed<=clips[index].length*END_BLEND:queued=true
        return
    if rest<=0.:index=0
    active=true
    linked=false
    queued=false
    cue_played=false
    hit=false
    elapsed=0.
    a.stop_input()
    actor.loot_time=2.
    if a.active>=0:socket=a.holder.global_transform

func stow(t):
    if a.active<0:return
    a.flash.hide()
    a.flare.hide()
    var root=a.carry.shoulder_frame(actor)
    var inv=root.affine_inverse()
    # The other hand may still be moving its item when a combo interrupts
    # a swap. Finish the remaining distance on both sides without a snap.
    docked=t>=1.
    for slot in 2:
        if not a.unlocked[slot]:continue
        var node=a.holder if slot==a.active else a.pack
        var mount=a.carry.rack_pose(actor,slot)
        if docked:
            node.global_transform=mount
            continue
        var progress=absf(float(slot)-a.carry.transfer)
        var k=clampf(progress/a.carry.ARC_END,0.,1.)
        var current=inv*node.global_transform
        var back=inv*mount
        var curve=a.carry.arc_pose(current,back,slot,t)
        var direct=current.interpolate_with(back,smoothstep(0.,1.,t))
        node.global_transform=root*curve.interpolate_with(direct,smoothstep(.03,.52,k))
    stowed=t>0.

func step(dt):
    if not active:
        rest=maxf(0.,rest-dt)
        return
    if g.done() or g.hero.trial or not g.hud.visible or g.windows.vaulting:
        reset()
        return
    if g.hud.bag.opened:return
    # Discard contacts that arrived during the clip rather than queueing an
    # unintended ranged action as the equipment returns to the hand.
    if a.mouse_fire or a.tap_shot or a.focus or not a.fingers.is_empty():a.stop_input()
    if a.active>=0:socket=a.holder.global_transform
    elapsed+=dt
    var clip=clips[index]
    var phase=clampf(elapsed/clip.length,0.,1.)
    if phase>=.265 and not cue_played:
        cue_played=true
        if g.sounds.has("swish"):
            g.sounds.swish.pitch_scale=[1.06,.97,.89][index]
            g.sounds.swish.play()
    # With one buffered press, crossfade to the next take without a frame
    # of locomotion between them. The world still advances under the feet.
    var attack=1. if linked else smoothstep(0.,.31,phase)
    var release=1.-smoothstep(END_BLEND,1.,phase)
    var chain=queued
    var blend=attack*(1. if chain else release)
    var lead=smoothstep(0.,.27,phase)
    var sk=actor.rig
    for i in joints.size():
        var id=joints[i]
        var base=sk.get_bone_pose_rotation(id)
        var target=clip.rotation_track_interpolate(i,elapsed)
        if linked and lead<1.:target=previous_pose[i].slerp(target,lead)
        sk.set_bone_pose_rotation(id,base.slerp(target,blend).normalized())
    var closed=(1. if linked else smoothstep(.015,.274,phase))*(1. if chain else 1.-smoothstep(.755,1.,phase))
    for id in actor.finger_index:
        var digit=actor.finger_index[id]
        var angle=FOLD[digit.x][digit.y]*(-1. if digit.z==0 else 1.)
        var clenched=actor.binds[id].basis*Basis(Vector3.BACK,angle)
        var base=sk.get_bone_pose_rotation(id)
        sk.set_bone_pose_rotation(id,base.slerp(clenched.get_rotation_quaternion(),closed).normalized())
    if phase>=HIT_PHASE and not hit:
        hit=true
        g.melee_hit()
    var follow=queued and phase>=.805
    if phase<1.:
        var take=1. if linked else clampf(phase/.417,0.,1.)
        stow(take*(1. if chain else 1.-clampf((phase-.61)/.39,0.,1.)))
    if follow:
        previous_pose.clear()
        for id in joints:previous_pose.append(sk.get_bone_pose_rotation(id))
        linked=true
        queued=false
        index=(index+1)%clips.size()
        elapsed=0.
        hit=false
        cue_played=false
    elif phase>=1.:
        stowed=false
        docked=false
        active=false
        linked=false
        rest=REST_DELAY
        index=(index+1)%clips.size()
