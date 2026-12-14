extends SceneTree
# Run from the project with --headless --script <absolute path to this file>.
const Book=preload("res://depth/logbook.gd")
var failures=0
func expect(value,context):
    if not value:
        failures+=1
        if failures<24:push_error("Depth check failed: "+context)

func _initialize():
    var b=Book.new(true)
    var count=0
    b.select("ocean")
    expect(b.exact("  КИТ! ")[0]=="Кит","punctuation")
    expect(b.exact("ДЕЛЬФИНЫ")[0]=="Дельфин","aliases")
    expect(b.exact("дельфни")==null and b.candidate("дельфни")[0]=="Дельфин","transposition")
    expect(b.candidate("ltkmaBy")[0]=="Дельфин","keyboard")
    expect(b.candidate("скат")==null,"avoid short false positive")
    expect(Book.reward(20)==12 and Book.reward(60)==204 and Book.reward(100)==700,"distance")
    for rank in range(21,101):
        expect(Book.reward(rank)>Book.reward(rank-1),"distinct rarity "+str(rank))
    var name="user://depth-check-%d.cfg"%Time.get_ticks_usec()
    var disk=Book.new(true,name)
    disk.select("ocean")
    disk.start()
    var until=disk.deadline
    disk=Book.new(true,name)
    disk.start()
    expect(absf(disk.deadline-until)<.01,"reopen cannot reset timer")
    expect(disk.commit("дельфни") and not disk.commit("Кит"),"single attempt")
    disk.suggest("Дельфин",20,"Словарь")
    disk.sound=false
    disk.save()
    var resume=Book.new(true,name)
    expect(resume.locked=="дельфни" and not resume.sound and resume.correction.word=="Дельфин","resume correction")
    expect(not resume.commit("Кит"),"no retry after reopen")
    resume.settle("ok","Дельфин",20)
    expect(not resume.settle("ok","Дельфин",20),"no doubled awards")
    resume=Book.new(true,name)
    expect(resume.station==1 and resume.solved==1 and resume.metres==12,"restore result")
    resume.start()
    resume.deadline=1.
    expect(not resume.commit("Тихий") and resume.record.status=="timeout" and resume.station==2 and resume.metres==12,"deadline")
    resume.start()
    resume.commit("проверить")
    resume=Book.new(true,name)
    expect(resume.locked=="проверить" and not resume.commit("новый ответ"),"retry only submitted text")
    resume.settle("miss")
    expect(resume.metres==12 and resume.attempt==2 and resume.station==2,"wrong answer gives another try")
    var left=resume.remaining()
    resume=Book.new(true,name)
    expect(resume.remaining()<=left+.05 and resume.attempt==2,"clock shared across attempts")
    resume.commit("повтор")
    resume.settle("miss")
    expect(resume.station==3 and resume.metres==12,"second miss advances")
    resume.start()
    resume.commit("ошибка")
    resume.settle("miss")
    var target=resume.question().answers[0]
    resume.commit(target[0])
    resume.settle("ok",target[0],target[1])
    expect(resume.station==4 and resume.solved==2,"can earn on second try")
    DirAccess.remove_absolute(ProjectSettings.globalize_path(name))
    var all=b.modes.mix
    expect(all.size()>=120,"broad pool")
    expect(b.modes.size()==9,"theme count")
    for mode in b.modes:
        for id in b.modes[mode]:
            expect(b.lookup.has(id) and (mode=="mix" or b.lookup[id].topic==mode),"active station "+id)
    b.questions=all.map(func(k):return b.lookup[k])
    for station in b.questions.size():
        b.station=station
        b.index_words()
        var q=b.question()
        expect(q.answers.size()>=10 and not q.hint.is_empty(),q.id+" clue")
        for row in q.answers:
            for i in row.size():
                if i==1:continue
                var word=str(row[i])
                expect(b.exact(word)==row,q.id+" "+word)
                count+=1
    b.select("ocean")
    b.station=9
    b.metres=Book.BOTTOM-700
    b.start()
    b.commit("ответ")
    b.settle("ok","ответ",100)
    expect(b.done() and b.metres==Book.BOTTOM and b.record.gain==700,"exact remaining distance")
    expect(b.local_rating(true).match.top==0,"no fake opponents")
    var record=b.best
    b.restart()
    expect(b.best==record and b.metres==0 and b.station==0 and not b.done(),"restart")
    b.player=2
    b.select("cinema")
    for j in Book.ROUNDS:
        b.start()
        var first=b.question().answers[0]
        b.commit(first[0])
        b.settle("ok",first[0],int(first[1]))
        expect(b.record.rank==int(first[1]),"rarity only")
        expect(b.recap[j].other!=first[0],"comparison")
    expect(b.done() and b.recap.size()==10 and b.rounds.size()==10,"review")
    expect(b.local_rating(true).game.top==100,"two distinct local players")
    b.player=1
    b.select("ocean")
    expect(b.local_rating(false).game.top==50,"winner")
    for id in b.modes:
        b.select(id)
        for j in 24:
            b.restart()
            var seen={}
            for k in b.order:seen[k]=true
            expect(b.order.size()==10 and seen.size()==10,"ten distinct")
            if id=="mix":
                var topics={}
                for item in b.questions:topics[item.topic]=true
                expect(topics.size()==10,"mixed hand")
    print("DEPTH_CHECK ",all.size()," stations / ",count," submitted variants / ",failures," failures")
    quit(1 if failures>0 else 0)
