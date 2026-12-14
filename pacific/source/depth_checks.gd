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
    var prev=0.
    var wrong="неизвестноеслово"
    expect(b.find_answer("  КИТ! ")[0]=="Кит","punctuation")
    expect(b.find_answer("ДЕЛЬФИНЫ")[0]=="Дельфин","aliases")
    expect(b.find_answer("дельфни")[0]=="Дельфин","transposition")
    expect(b.find_answer("ltkmaBy")[0]=="Дельфин","keyboard")
    expect(not b.find_answer(wrong),"unknown")
    var name="user://depth-check-%d.cfg"%Time.get_ticks_usec()
    var disk=Book.new(true,name)
    disk.log_word(wrong)
    disk.accept(disk.find_answer("Кит"))
    disk.sound=false
    disk.save()
    var resume=Book.new(true,name)
    expect(resume.found.size()==1 and resume.points>0 and not resume.sound,"resume")
    expect(resume.unknown[resume.question().id].has(wrong),"saved candidate")
    expect(not resume.accept(resume.find_answer("киты")),"saved duplicate")
    resume.advance()
    resume=Book.new(true,name)
    expect(resume.station==1 and resume.solved==1 and resume.found.is_empty(),"advance and reopen")
    DirAccess.remove_absolute(ProjectSettings.globalize_path(name))
    while not b.done():
        var q=b.question()
        expect(q.answers.size()>=3,q.id+" minimum answer pool")
        expect(not b.hint().is_empty(),q.id+" clue")
        expect(not b.hint().is_empty(),q.id+" second clue")
        for row in q.answers:
            for i in row.size():
                if i==1:continue
                var word=str(row[i])
                expect(b.find_answer(word)==row,q.id+" "+word)
                count+=1
        for row in q.answers.slice(0,3):
            expect(b.accept(row),q.id+" accept")
            expect(not b.accept(row),q.id+" duplicate")
        b.advance()
        expect(b.depth()>prev,q.id+" depth")
        prev=b.depth()
    expect(b.solved==b.questions.size() and b.depth()==Book.BOTTOM,"finish")
    var record=b.best
    b.restart()
    expect(b.best==record and b.points==0 and b.station==0 and not b.done(),"restart")
    print("DEPTH_CHECK ",b.questions.size()," stations / ",count," words and aliases / ",failures," failures")
    quit(1 if failures>0 else 0)
