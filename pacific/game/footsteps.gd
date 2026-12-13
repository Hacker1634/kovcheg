extends Node
## Trigger contact from the planted foot, including on slopes, cuts and landings.
var banks=[]
var index=0
var cooldown=0.
var previous=0
var airborne=false
var variant=0
const RHYTHM=[0,1,2,1,0,2,0,2,1,2,0,1]
const PITCH=[1.012,.98,.957,1.019,1.05,.989,.96,1.02,1.03,1.,.989,.957]

func _ready():
    for clip in ["step1","step2","step3","landing","wood1","wood2","wood3","tile1","tile2","tile3"]:
        var audio=AudioStreamPlayer.new()
        audio.stream=load("res://art/"+clip+".wav")
        add_child(audio)
        banks.append(audio)

func reset():
    airborne=false
    previous=0
    cooldown=0.
    for audio in banks:audio.stop()

func update(hero,dt):
    if dt<=0.:return
    cooldown=maxf(0.,cooldown-dt)
    var plants=hero.actor.plants
    var feet=(1 if plants[0]!=null else 0)|(2 if plants[1]!=null else 0)
    var contact=(feet & ~previous)!=0
    previous=feet
    if hero.rise>.06:airborne=true
    if hero.rise>0.:return
    if airborne:
        airborne=false
        cooldown=.16
        banks[3].volume_db=-2.
        banks[3].pitch_scale=1.+hero.speed*.008
        banks[3].play()
        return
    var turning=hero.actor.foot_turn.planted
    if not turning and (not contact or hero.speed<.66):return
    if cooldown>0. or hero.actor.launch_left>0.:return
    var pace=smoothstep(.66,6.6,hero.speed)
    var door=hero.interiors.entry_for(hero.at)
    var bank=hero.street.floor_banks.get(door,0)
    variant=bank+RHYTHM[index]
    var audio=banks[variant]
    audio.pitch_scale=PITCH[index]+.012*pace
    audio.volume_db=-10. if turning else lerpf(-6.,-.7,pace)
    audio.play()
    index=(index+1)%RHYTHM.size()
    cooldown=.093 if turning else lerpf(.23,.146,pace)
