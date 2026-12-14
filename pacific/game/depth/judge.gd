extends Node
## Only a question ID and the submitted term cross this boundary.
signal verdict(result)
const OFFLINE={"decision":"unavailable"}
var request:HTTPRequest
var callback
var active=false
var timer:Timer

func _ready():
    timer=Timer.new()
    timer.one_shot=true
    timer.timeout.connect(func():finish(OFFLINE))
    add_child(timer)

func check(station:String,word:String):
    if active:return
    active=true
    timer.start(16.)
    if OS.has_feature("web"):
        var host=JavaScriptBridge.get_interface("window")
        if host and host.pacificJudge!=null:
            callback=JavaScriptBridge.create_callback(on_web)
            host.pacificJudge(station,word,callback)
        else:finish(OFFLINE)
        return
    request=HTTPRequest.new()
    request.timeout=14.
    request.body_size_limit=4096
    request.max_redirects=0
    add_child(request)
    request.request_completed.connect(on_response)
    var headers=PackedStringArray(["Content-Type: application/json","X-Depth-Client: native"])
    var data=JSON.stringify({"station":station,"answer":word})
    if request.request("http://127.0.0.1:8013/api/depth/local",headers,HTTPClient.METHOD_POST,data)!=OK:
        finish(OFFLINE)

func on_response(result,code,_headers,data):
    if result==HTTPRequest.RESULT_SUCCESS and code==200:
        finish(JSON.parse_string(data.get_string_from_utf8()))
    elif code==422:finish({"decision":"no"})
    else:finish(OFFLINE)

func on_web(arguments):
    if active and arguments.size()>0:finish(JSON.parse_string(str(arguments[0])))

func finish(reply):
    if not active:return
    active=false
    timer.stop()
    if request:
        request.cancel_request()
        request.queue_free()
        request=null
    if not reply is Dictionary or reply.get("decision","") not in ["no","yes","typo"]:
        verdict.emit(OFFLINE)
        return
    if reply.decision!="no":
        if typeof(reply.get("name"))!=TYPE_STRING or reply.name.strip_edges().is_empty() or reply.name.length()>64:
            verdict.emit(OFFLINE)
            return
        if typeof(reply.get("rank")) not in [TYPE_INT,TYPE_FLOAT] or reply.rank<20 or reply.rank>100:
            verdict.emit(OFFLINE)
            return
    verdict.emit(reply)
