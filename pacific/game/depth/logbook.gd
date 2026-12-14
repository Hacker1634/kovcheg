extends RefCounted
## Each local pilot keeps an independent hand, deadline and personal best per game.
const LATIN="qwertyuiop[]asdfghjkl;'zxcvbnm,."
const RUS="йцукенгшщзхъфывапролджэячсмитьбю"
const BOTTOM=7000
const LIMIT=25
const ROUNDS=10
const PILOTS=4
var path="user://depth.cfg"
var cfg=ConfigFile.new()
var questions=[]
var station=0
var metres=0
var best=0
var record={}
var locked=""
var correction={}
var deadline=0.
var sound=true
var solved=0
var order=[]
var dictionary={}
var compact={}
var forms={}
var phrases={}
var punctuation=RegEx.new()
var deadline_ticks=0
var lookup={}
var modes={}
var mode="ocean"
var player=1
var rounds=[]
var attempt=1
var time_bank=0.
var recap=[]
var cycle=[]
var section=""
var rejected=""
var prior_best=0

func _init(test=false,save_path=""):
    if test:path=save_path
    punctuation.compile("[^а-яa-z0-9ієїґў]+")
    for q in JSON.parse_string(FileAccess.get_file_as_string("res://depth/catalog.json")).questions:
        lookup[q.id]=q
    modes=JSON.parse_string(FileAccess.get_file_as_string("res://depth/modes.json"))
    if not path.is_empty():cfg.load(path)
    # Previous formats stay untouched. Ten-question matches use separate records.
    sound=cfg.get_value("log","sound",true)
    player=clampi(int(cfg.get_value("log","pilot",1)),1,PILOTS)
    select(cfg.get_value("log","theme10","mix"))

func id_for(p,game):
    return "ten_%d_%s"%[p,game]

func select(id):
    mode=id if modes.has(id) else "ocean"
    section=id_for(player,mode)
    best=int(cfg.get_value(section,"record_m",0))
    prior_best=int(cfg.get_value(section,"previous",best))
    order=cfg.get_value(section,"order",[])
    cycle=cfg.get_value(section,"pool",[])
    if order.size()!=ROUNDS or not order.all(func(k):return k in modes[mode]):
        deal()
        return
    questions=order.map(func(k):return lookup[k])
    station=clampi(int(cfg.get_value(section,"station",0)),0,ROUNDS)
    solved=clampi(int(cfg.get_value(section,"solved",0)),0,station)
    recap=cfg.get_value(section,"recap",[])
    metres=clampi(int(cfg.get_value(section,"metres",0)),0,BOTTOM)
    record=cfg.get_value(section,"result",{})
    deadline=float(cfg.get_value(section,"deadline",0.))
    locked=cfg.get_value(section,"sent","")
    correction=cfg.get_value(section,"correction",{})
    attempt=int(cfg.get_value(section,"attempt",1))
    time_bank=float(cfg.get_value(section,"time",0.))
    rounds=cfg.get_value(section,"rounds",[])
    rejected=cfg.get_value(section,"rejected","")
    if rounds.size()!=station or recap.size()!=station:
        deal()
        return
    deadline_ticks=Time.get_ticks_msec()+int(1000.*clampf(deadline-Time.get_unix_time_from_system(),0.,LIMIT))
    index_words()

func save():
    cfg.set_value("log","sound",sound)
    cfg.set_value("log","pilot",player)
    cfg.set_value("log","theme10",mode)
    if done():cfg.set_value(section,"played",true)
    for pair in [["station",station],["order",order],["metres",metres],["record_m",best],
            ["solved",solved],["result",record],["deadline",deadline],["attempt",attempt],
            ["time",time_bank],["rounds",rounds],["recap",recap],
            ["pool",cycle],["previous",prior_best],["rejected",rejected],["sent",locked],["correction",correction]]:
        cfg.set_value(section,pair[0],pair[1])
    if not path.is_empty():cfg.save(path)

func deal():
    var first=not cfg.has_section_key(section,"order")
    order=[]
    if mode=="mix":
        var buckets={}
        for id in modes.mix:
            var topic=lookup[id].topic
            if not buckets.has(topic):buckets[topic]=[]
            buckets[topic].append(id)
        for group in buckets.values():
            var fresh=group.filter(func(k):return k not in cycle)
            order.append((fresh if not fresh.is_empty() else group).pick_random())
        order.shuffle()
        cycle=order.duplicate()
    else:
        cycle=cycle.filter(func(k):return k in modes[mode])
        while order.size()<ROUNDS:
            if cycle.is_empty():
                cycle=modes[mode].duplicate()
                cycle.shuffle()
                if first and mode=="ocean":
                    for id in ["water_world","whale_song"]:
                        cycle.erase(id)
                        cycle.push_front(id)
                if first and mode in ["cinema","music","cars","games","sport","animals"]:
                    var lead=modes[mode].front()
                    cycle.erase(lead)
                    cycle.push_front(lead)
            var id=cycle.pop_front()
            if id in order:cycle.append(id)
            else:order.append(id)
    questions=order.map(func(k):return lookup[k])
    station=0
    solved=0
    metres=0
    prior_best=best
    record={}
    locked=""
    correction={}
    rejected=""
    attempt=1
    time_bank=0.
    deadline=0.
    rounds=[]
    recap=[]
    index_words()

func restart():
    deal()
    save()

func done():
    return station>=questions.size()

func question():
    return questions[station]

func start():
    if done() or deadline>0. or not locked.is_empty():return
    record={}
    attempt=1
    rejected=""
    time_bank=LIMIT
    resume_clock()

func resume_clock():
    deadline=Time.get_unix_time_from_system()+time_bank
    deadline_ticks=Time.get_ticks_msec()+int(1000*time_bank)
    save()

func remaining():
    if deadline<=0.:return 0.
    return clampf(minf(deadline-Time.get_unix_time_from_system(),(deadline_ticks-Time.get_ticks_msec())*.001),0.,LIMIT)

func commit(word:String):
    if done() or not locked.is_empty() or deadline<=0.:return false
    time_bank=remaining()
    if time_bank<=0.:
        settle("timeout")
        return false
    if normalize(word).is_empty():return false
    locked=word.strip_edges().left(64)
    deadline=0.
    save()
    return true

static func reward(rank:int):
    var step=clampi(rank-20,0,80)
    return 12+step+floori((608.*step*step+3200.)/6400.)

func suggest(word:String,rank:int,source:String):
    if done() or locked.is_empty() or not correction.is_empty():return
    correction={"word":word,"rank":rank,"source":source}
    save()

func settle(status:String,word="",rank=0,source=""):
    if done() or not record.is_empty():return false
    if status=="timeout":
        if deadline<=0. or remaining()>0.:return false
    elif locked.is_empty():return false
    if status in ["miss","declined","unavailable"] and attempt==1 and time_bank>.0:
        rejected=locked
        locked=""
        correction={}
        attempt=2
        resume_clock()
        return true
    var gain=0
    if status=="ok":
        if word.is_empty() or rank<20 or rank>100:return false
        gain=reward(rank)
        solved+=1
        metres+=gain
    var pool=question().answers
    var frequent=pool[0]
    var unusual=pool.back()
    for row in pool:
        if int(row[1])>=maxi(rank+10,79) and row[0]!=word:
            unusual=row
            break
    if gain>0 and gain>=reward(int(unusual[1])):unusual=frequent
    rounds.append({"station":question().id,"word":word if status=="ok" else ""})
    record={"status":status,"gain":gain,"word":word if status=="ok" else locked,"source":source,
            "rank":rank,"other":unusual[0],"other_rank":int(unusual[1]),"common":frequent[0],
            "common_rank":int(frequent[1]),"question":question().text,"attempt":attempt}
    recap.append(record.duplicate())
    deadline=0.
    locked=""
    correction={}
    station+=1
    if done():best=maxi(best,metres)
    index_words()
    save()
    return true

func local_table(total=false):
    var entries=[]
    for p in range(1,PILOTS+1):
        var score=0
        var played=false
        for id in modes:
            if not total and id!=mode:continue
            var s=id_for(p,id)
            if int(cfg.get_value(s,"station",0))==ROUNDS or int(cfg.get_value(s,"record_m",0))>0 or cfg.get_value(s,"played",false):
                score+=int(cfg.get_value(s,"record_m",0))*10
                played=true
        if played:entries.append({"name":"Игрок %d"%p,"score":score,"mine":p==player})
    entries.sort_custom(func(a,b):return a.score>b.score)
    for i in entries.size():
        entries[i].rank=entries[i-1].rank if i>0 and entries[i-1].score==entries[i].score else i+1
    return entries

func stats(entries,current=false):
    var score=-1
    for row in entries:
        if row.mine:score=row.score
    if current and done():score=metres*10
    var place=0
    if score>=0:
        place=1
        for row in entries:
            if not row.mine and row.score>score:place+=1
    var n=entries.size()
    return {"score":maxi(0,score),"rank":place,"count":n,"top":ceili(100.*place/n) if n>1 else 0}

func local_rating(current=false):
    var a=local_table()
    var b=local_table(true)
    return {"board":a,"overall":b,"match":stats(a,current),"game":stats(b)}

func normalize(word:String):
    return punctuation.sub(word.to_lower().replace("ё","е")," ",true).strip_edges()

func flip(word:String):
    var result=""
    for letter in word.to_lower():
        var k=LATIN.find(letter)
        result+=RUS[k] if k>=0 else letter
    return normalize(result)

func unique(index:Dictionary,key:String,row:Array):
    if not index.has(key):index[key]=row
    elif index[key]!=row:index[key]=null

func stems(key:String):
    var result=[]
    if key.length()<4:return result
    for ending in ["ами","ями","ого","его","ому","ему","ыми","ими","ой","ых","их","ах","ях","ов","ев","ей","ом","ем","ий","ая","яя","ый","ое","ее","ые","ие","ую","юю","а","я","ы","и","у","ю","е","о","ь","й",""]:
        if key.ends_with(ending) and key.length()-ending.length()>=4:
            result.append(key.left(key.length()-ending.length()))
    return result

func index_words():
    dictionary.clear()
    compact.clear()
    forms.clear()
    phrases.clear()
    if done():return
    for row in question().answers:
        for i in row.size():
            if i==1:continue
            var k=normalize(str(row[i]))
            if k.is_empty():continue
            dictionary[k]=row
            unique(compact,k.replace(" ",""),row)
            if k.contains(" "):
                var words=k.split(" ")
                words.sort()
                unique(compact," ".join(words),row)
                unique(phrases,phrase_key(words),row)
            else:
                for stem in stems(k):unique(forms,stem,row)

# A conservative second pass for multiword answers with Russian declension.
func phrase_key(words):
    var bases=[]
    for word in words:
        var variants=stems(word)
        bases.append(variants[0] if not variants.is_empty() else word)
    bases.sort()
    return " ".join(bases)

# Bounded Damerau distance 1, with no quadratic table on the mobile path.
func near(a:String,b:String):
    var n=a.length()
    var m=b.length()
    if absi(n-m)>1 or mini(n,m)<5:return false
    var i=0
    while i<mini(n,m) and a[i]==b[i]:i+=1
    if i==mini(n,m):return true
    if n<m:return a.substr(i)==b.substr(i+1)
    if n>m:return a.substr(i+1)==b.substr(i)
    return a.substr(i+1)==b.substr(i+1) or (i+1<n and a[i]==b[i+1] and a[i+1]==b[i] and a.substr(i+2)==b.substr(i+2))

func exact(word:String):
    var key=normalize(word)
    if key.is_empty():return null
    if dictionary.has(key):return dictionary[key]
    return compact.get(key.replace(" ",""))

func candidate(word:String):
    var key=normalize(word)
    if key.is_empty() or key.is_valid_int():return null
    var other=flip(word) if word.length()>=3 else key
    # Close numbers or adjacent sequels must not turn into a different title.
    for ch in key:
        if ch>="0" and ch<="9":return null
    if dictionary.has(other):return dictionary[other]
    var matches=[]
    for k in [key,other]:
        var direct=compact.get(k.replace(" ",""))
        if direct:return direct
        if k.contains(" "):
            var words=k.split(" ")
            words.sort()
            direct=compact.get(" ".join(words))
            if direct:return direct
            var grouped=phrases.get(phrase_key(words))
            if grouped and grouped not in matches:matches.append(grouped)
        else:
            for stem in stems(k):
                var form=forms.get(stem)
                if form and form not in matches:matches.append(form)
        if k==other:break
    if matches.size()==1:return matches[0]
    if key.length()<5:return null
    var result=null
    for alias in dictionary:
        if not near(key,alias):continue
        if result!=null and dictionary[alias]!=result:return null
        result=dictionary[alias]
    return result
