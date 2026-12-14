extends RefCounted
## Each station owns its aliases. No typed text leaves the installation.
const LATIN="qwertyuiop[]asdfghjkl;'zxcvbnm,."
const RUS="йцукенгшщзхъфывапролджэячсмитьбю"
const BOTTOM=10920.
var path="user://depth.cfg"
var cfg=ConfigFile.new()
var questions=[]
var station=0
var points=0
var best=0
var found=[]
var unknown={}
var dictionary={}
var compact={}
var forms={}
var phrases={}
var punctuation=RegEx.new()
var sound=true
var tips=0
var solved=0
var order=[]

func _init(test=false,save_path=""):
    if test:path=save_path
    punctuation.compile("[^а-яa-z0-9ієїґў]+")
    questions=JSON.parse_string(FileAccess.get_file_as_string("res://depth/catalog.json")).questions
    if not path.is_empty():cfg.load(path)
    best=int(cfg.get_value("log","best",0))
    sound=cfg.get_value("log","sound",true)
    unknown=cfg.get_value("log","pending",{})
    var lookup={}
    for q in questions:lookup[q.id]=q
    order.assign(cfg.get_value("log","order",[]))
    if order.size()!=questions.size() or not order.all(func(k):return lookup.has(k)):
        for q in questions:
            if not order.has(q.id):order.append(q.id)
        order=order.filter(func(k):return lookup.has(k))
    questions=order.map(func(k):return lookup[k])
    station=clampi(int(cfg.get_value("log","station",0)),0,questions.size())
    solved=clampi(int(cfg.get_value("log","solved",0)),0,station)
    points=maxi(0,int(cfg.get_value("log","points",0)))
    tips=clampi(int(cfg.get_value("log","tips",0)),0,2)
    if not done():
        for word in cfg.get_value("log","words",[]):
            for entry in question().answers:
                if word==entry[0]:found.append(entry)
    index_words()

func save():
    if path.is_empty():return
    for pair in [["station",station],["order",order],["best",best],["points",points],["solved",solved],["words",found.map(func(row):return row[0])],["sound",sound],["pending",unknown],["tips",tips]]:
        cfg.set_value("log",pair[0],pair[1])
    cfg.save(path)

func restart():
    var rng=RandomNumberGenerator.new()
    for i in range(order.size()-1,0,-1):
        var j=rng.randi_range(0,i)
        var first=order[i]
        order[i]=order[j]
        order[j]=first
    var lookup={}
    for q in questions:lookup[q.id]=q
    questions=order.map(func(k):return lookup[k])
    station=0
    solved=0
    points=0
    next_question()

func done():
    return station>=questions.size()

func question():
    return questions[station]

func depth():
    return roundf(BOTTOM*pow(float(station)/questions.size(),1.72))

func advance():
    if done():return
    if found.size()>0:solved+=1
    station+=1
    next_question()

func next_question():
    tips=0
    found.clear()
    index_words()
    save()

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

func find_answer(word:String):
    var key=normalize(word)
    if key.is_empty():return null
    if dictionary.has(key):return dictionary[key]
    if key.is_valid_int():return compact.get(key)
    var other=flip(word) if word.length()>=3 else key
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

func log_word(word:String):
    var key=normalize(word)
    if key.is_empty():return
    var id=question().id
    if not unknown.has(id):unknown[id]=[]
    if key not in unknown[id] and unknown[id].size()<32:unknown[id].append(key.left(64))
    save()

func score(row):
    return int(row[1])

func accept(row):
    if not row or found.has(row) or found.size()>=3:return false
    found.append(row)
    points+=score(row)
    best=maxi(best,points)
    save()
    return true

func hint():
    if tips==0:
        tips=1
        save()
        return question().hint
    tips=2
    save()
    for row in question().answers:
        if row not in found:
            var word=str(row[0])
            if word.length()<3:return "Один из вариантов   ·   "+word
            return "Подсказка   ·   "+word.left(1)+" "+"•".repeat(word.length()-2)+" "+word.right(1)
    return question().hint
