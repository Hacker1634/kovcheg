extends Control
## A small, once-baked floor plan. The radar and the markers share the same world extent.
const CENTER=Vector2(0.,-22.5)
const SPAN=82.
const PPM=5.
var game

func uv(p:Vector2):
    return (p-CENTER)/SPAN+Vector2.ONE*.5

func patch(im,node,corner,end,col):
    var a=node.to_global(Vector3(corner.x,0,-corner.y))
    var b=node.to_global(Vector3(end.x,0,-end.y))
    var p=uv(Vector2(a.x,a.z))*PPM*SPAN
    var q=uv(Vector2(b.x,b.z))*PPM*SPAN
    var bounds=Rect2i(Vector2i(p.min(q).round()),Vector2i((q-p).abs().round()))
    bounds=bounds.intersection(Rect2i(0,0,im.get_width(),im.get_height()))
    if bounds.has_area():im.fill_rect(bounds,col)

func setup(g):
    game=g
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var im=Image.create_empty(int(SPAN*PPM),int(SPAN*PPM),false,Image.FORMAT_RGBA8)
    var wall=Color("#577182")
    var room=Color("#2b4858")
    var walk=Color("#405d68")
    var passage=Color("#8cd9cf")
    for pair in g.street.buildings:
        var n=pair[0]
        if pair[1]=="diner":
            patch(im,n,Vector2(2.26,-8.),Vector2(10.21,8.),wall)
            patch(im,n,Vector2(2.7,-7.55),Vector2(9.78,7.55),room)
            patch(im,n,Vector2(-1.68,-5.82),Vector2(2.8,-3.99),walk)
            patch(im,n,Vector2(2.1,-5.82),Vector2(2.97,-3.99),passage)
        else:
            patch(im,n,Vector2(-12.81,-.87),Vector2(-5.31,5.56),wall)
            patch(im,n,Vector2(-12.4,-.46),Vector2(-5.71,5.16),room)
            patch(im,n,Vector2(-12.81,-5.53),Vector2(-4.41,-.89),wall)
            patch(im,n,Vector2(-12.35,-5.14),Vector2(-4.83,-1.29),room)
            patch(im,n,Vector2(-5.84,-.29),Vector2(2.,1.55),walk)
            patch(im,n,Vector2(-5.94,-.29),Vector2(-5.,1.55),passage)
            patch(im,n,Vector2(-4.92,-4.91),Vector2(2.,-1.52),walk)
            patch(im,n,Vector2(-5.,-4.91),Vector2(-4.12,-1.52),passage)
    get_parent().material.set_shader_parameter("homes",ImageTexture.create_from_image(im))

func _draw():
    if not game:return
    var at=uv(game.hero.at)*size
    for i in game.cases.size():
        if game.cases[i].age>=0.:continue
        var p=uv(game.hero.cases[i])*size
        if at.distance_squared_to(p)<42.:continue
        var s=3.05
        var ink=Color("#0c1a28")
        draw_rect(Rect2(p-Vector2.ONE*(s+1.),Vector2.ONE*(s*2.+2.)),ink)
        draw_rect(Rect2(p-Vector2.ONE*s,Vector2.ONE*s*2.),Color("#ffd267"))
        draw_line(p-Vector2(s,0),p+Vector2(s,0),ink,1.)
