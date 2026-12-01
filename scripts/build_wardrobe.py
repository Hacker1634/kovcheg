"""Append the replacement character and wardrobe to the custom mesh bundle.

Usage: PYTHONPATH=. python3 scripts/build_wardrobe.py RELEASE/media/custom static/img/wardrobe
"""
from functools import cache
from math import cos, pi, sin
from pathlib import Path
import gzip
import json
import sys

from PIL import Image, ImageDraw

from app.wardrobe_catalog import COLLECTION, STARTER_CODES
from build_custom_models import Mesh, add, box, color, dot, material, mul, norm

PX = .109
FLOOR = -1.755
WAIST = FLOOR + 12 * PX
SHOULDER = WAIST + 12 * PX
HEAD = 8 * PX
DEPTH = 4 * PX
ARM = 3 * PX
ARM_X = (HEAD + ARM) / 2
SHOE = 3 * PX
SKIN = "#dba783"
FACES = (
    ("front", (0, 0, 1), (1, 0, 0), (0, 1, 0)),
    ("back", (0, 0, -1), (-1, 0, 0), (0, 1, 0)),
    ("right", (1, 0, 0), (0, 0, -1), (0, 1, 0)),
    ("left", (-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    ("top", (0, 1, 0), (1, 0, 0), (0, 0, -1)),
    ("bottom", (0, -1, 0), (1, 0, 0), (0, 0, 1)),
)


@cache
def fabric(tint):
    return material(tint, 0, .77)


def quad(mesh, corners, normal, tint):
    mesh.quad(*(mesh.vertex(point, normal, fabric(tint)) for point in corners))


def textile(mesh, center, dimensions, grid, paint):
    """Each texel replaces its surface region. No raised or coincident decals."""
    half = tuple(side / 2 for side in dimensions)
    for face, n, u, v in FACES:
        cols = int(dot(tuple(abs(i) for i in u), grid))
        rows = int(dot(tuple(abs(i) for i in v), grid))
        for y in range(rows):
            x = 0
            while x < cols:
                tint = paint(face, x, y, cols, rows)
                end = x + 1
                while end < cols and paint(face, end, y, cols, rows) == tint:
                    end += 1
                def point(i, j):
                    return tuple(center[k] + half[k] * (n[k] + u[k] * (2*i/cols - 1)
                                 + v[k] * (1 - 2*j/rows)) for k in range(3))
                quad(mesh, (point(x, y+1), point(end, y+1), point(end, y), point(x, y)), n, tint)
                x = end


def head(mesh, g):
    look = (
        "........", "........", "........", "........",
        ".BE..EB.", ".WE..EW.", "...sn...", "...mm...",
    )
    tones = {"B": "#6b4a43", "W": "#f1e0cc", "E": "#334758", "s": "#bf8a6d",
             "n": "#d19a77", "m": "#976b5d", ".": SKIN}

    def paint(face, x, y, w, h):
        if g is None:
            return tones[look[y][x]] if face == "front" else SKIN
        if g.finish == "crop":
            if face == "top" or (face == "back" and y < 5) or (face in ("left", "right") and y < 3):
                return g.primary
            if face != "front":
                return SKIN
            if y < 2 or (y == 2 and x in (0, 1, 2, 6, 7)) or (y == 3 and x in (0, 7)):
                return g.primary
            return "#40373d" if look[y][x] == "B" else tones[look[y][x]]
        if face == "top":
            return g.detail if g.finish in ("beanie", "cap") and x in (0, w-1) else g.primary
        if face == "bottom":
            return SKIN
        if face != "front":
            limit = 5 if face == "back" or g.finish == "hood" else 3
            if y < limit:
                return g.detail if (x * 3 + y) % 11 == 0 else g.primary
            return ("#c48e72" if y in (4, 5) and 3 <= x <= 4 else SKIN)
        if g.finish == "hood" and (y <= 2 or x in (0, 7)):
            return g.detail if (x + y) % 7 == 0 else g.primary
        if g.finish == "beanie" and y <= 2:
            return g.detail if y == 2 or x % 3 == 0 else g.primary
        if g.finish == "cap" and y <= 2:
            return g.detail if y == 2 else g.primary
        if y < 2 or (y == 2 and x in (0, 1, 2, 6, 7)) or (y == 3 and x in (0, 7)):
            return g.detail if (x + 3 * y) % 9 == 4 else g.primary
        return tones[look[y][x]]

    textile(mesh, (0, SHOULDER + HEAD/2, 0), (HEAD, HEAD, HEAD), (8,8,8), paint)


def torso(mesh, g):
    def paint(face, x, y, w, h):
        if face == "top":
            return SKIN if 2 <= x <= 5 and 1 <= y <= 2 else g.detail
        if face == "bottom" or y == h-1:
            return g.detail
        if g.finish == "knit" and y in (3,4,5,8):
            return g.detail if (x + y) % 3 != 0 else g.primary
        if face != "front":
            return g.detail if face in ("left", "right") and x == 1 else g.primary
        if g.finish == "zip" and x == 4:
            return g.detail
        if g.finish == "henley" and x in (3,4) and y in (0,2,4):
            return g.detail
        if g.finish == "tee" and y in (0,1) and x in (2,3,4,5):
            return g.detail
        if g.finish != "knit" and y in (4,5) and x in (1,2):
            return g.detail
        return g.primary

    textile(mesh, (0, (WAIST+SHOULDER)/2, 0), (HEAD, 12*PX, DEPTH), (8,12,4), paint)

    def sleeve(face, x, y, w, h):
        short = g.finish == "tee"
        if y >= 4 and short:
            return SKIN
        if (y == 3 and short) or (y >= h-2 and not short):
            return g.detail
        if g.finish == "knit" and y in (3,4,5) and (x+y) % 3:
            return g.detail
        return g.primary

    length = 10 * PX
    for sign in (-1, 1):
        textile(mesh, (sign * ARM_X, SHOULDER-length/2, 0), (ARM,length,DEPTH), (3,10,4), sleeve)


def legs(mesh, g):
    length = 9 * PX
    for sign in (-1, 1):
        def paint(face, x, y, w, h):
            if g.finish == "shorts" and y >= 6 and face != "top":
                return SKIN
            if y in (0, h-1):
                return g.detail
            if g.finish == "cargo" and face != "back" and y in (3,4,6) and x in (1,2):
                return g.detail
            if g.finish == "denim" and face == "front" and (y in (2,6) or (y < 4 and x == 1)):
                return g.detail
            if g.finish == "track" and face == "front" and x == (0 if sign < 0 else 3):
                return g.detail
            if g.finish == "shorts" and y == 5:
                return g.detail
            return g.primary

        textile(mesh, (sign*HEAD/4, WAIST-length/2, 0),
                (HEAD/2,length,DEPTH), (4,9,4), paint)


def feet(mesh, g):
    def paint(face, x, y, w, h):
        if face == "bottom" or (face != "top" and y == h-1):
            return g.detail if g.finish == "trainer" else "#3e393b"
        if face == "front" and y == 0 and x in (1,2):
            return g.detail
        if face in ("left", "right") and g.finish == "trainer" and y == 1 and x in (1,2):
            return g.detail
        return g.primary

    for sign in (-1, 1):
        textile(mesh, (sign*HEAD/4, FLOOR+SHOE/2, 0), (HEAD/2,SHOE,DEPTH), (4,3,4), paint)


LETTER = (
    "KK....KK", "KK...KK.", "KK..KK..", "KK.KK...", "KKKK....",
    "KK.KK...", "KK..KK..", "KK...KK.", "KK....KK",
)
CUBE = (
    "....TT....", "..TTTTTT..", "TTTTTTTTTT",
    "LLLLTTSSSS", "LLLLLSSSSS", "LLLLLSSSSS", "LLLLLSSSSS",
    "LLLLLSSSSS", "..LLLSSS..", "....LS....",
)
RAINBOW = ("#e6818f", "#efa261", "#f0ce6e", "#8bc49c", "#75a9db", "#aa94cd")
AURORA = ("#31536e", "#45637f", "#6ca6ad", "#96d1b6", "#b4e4c8")


def cape(mesh, g):
    width, height = 12, 24
    top, length = SHOULDER - .04, 1.83
    def point(i, j, outside):
        across = 2 * i / width - 1
        tip = j / height
        return (-across * (.382 + .038 * tip), top - length * tip,
                -DEPTH/2 - .018 - .295 * tip - .018 * across**2 - (.027 if outside else 0))

    def design(x, y):
        if x in (0, width-1) or y in (0, height-1):
            return g.detail if g.finish not in ("spectrum", "aurora") else g.primary
        if g.finish == "letter" and 2 <= x < 10 and 6 <= y < 15 and LETTER[y-6][x-2] == "K":
            return g.detail
        if g.finish == "cube" and 1 <= x <= 10 and 6 <= y < 16:
            return {"T": "#fff8eb", "L": "#f7e9d7", "S": "#d5dceb"}.get(CUBE[y-6][x-1], g.primary)
        if g.finish == "spectrum":
            stripe = (y + abs(x-5)) % 13
            return RAINBOW[stripe] if stripe < len(RAINBOW) else g.primary
        if g.finish == "aurora":
            ribbon = y - (7 + round(3 * sin(x * .56)))
            if 0 <= ribbon < len(AURORA):
                return AURORA[ribbon]
            return g.detail if (x, y) in ((3, 5), (8, 4), (7, 17), (4, 20)) else g.primary
        return g.primary

    for outside in (True, False):
        for y in range(height):
            for x in range(width):
                corners = [point(x,y+1,outside),point(x+1,y+1,outside),point(x+1,y,outside),point(x,y,outside)]
                normal = norm((.08 * (x-5.5)/6, .16, -1))
                quad(mesh, corners if outside else corners[::-1],
                     normal if outside else mul(normal, -1), design(x,y) if outside else g.primary)
    for edge, normal in (((0, 0, 0, height), (1,0,0)), ((width, height, width,0), (-1,0,0)),
                         ((width,0,0,0), (0,1,0)), ((0,height,width,height), (0,-1,0))):
        x,y,a,b = edge
        quad(mesh, (point(x,y,False),point(a,b,False),point(a,b,True),point(x,y,True)), normal, g.primary)


def avatar_assets():
    bald = Mesh()
    head(bald, None)
    assets = {"person_head_base": bald}
    makers = {"head": head, "torso": torso, "legs": legs, "feet": feet, "cape": cape}
    for g in COLLECTION:
        mesh = Mesh()
        makers[g.slot](mesh, g)
        assets[g.code] = mesh
    hands = Mesh()
    for sign in (-1, 1):
        box(hands, (sign*ARM_X, WAIST+PX, 0), (ARM,2*PX,DEPTH), fabric(SKIN), bevel=0)
    ground = Mesh()
    quad(ground, ((-1.02,FLOOR-.009,.81),(1.02,FLOOR-.009,.81),(1.02,FLOOR-.009,-.99),
                  (-1.02,FLOOR-.009,-.99)), (0,1,0), "#202838")
    return {"person": hands, "person_ground": ground, **assets}


def thumbnail(path, meshes, yaw=-.45, pitch=.24):
    # Small, clean orthographic rendering for the inventory and WebGL fallback.
    size = 468
    image = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(image)
    c,s,p,q = cos(yaw),sin(yaw),cos(pitch),sin(pitch)

    def project(v):
        x,y,z = v
        xx,zz = x*c+z*s, -x*s+z*c
        return xx, y*p-zz*q, y*q+zz*p

    parts = [([project(v[0]) for v in m.vertices],m) for m in meshes]
    verts = [v for points,_ in parts for v in points]
    left,low = min(x for x,_,_ in verts),min(y for _,y,_ in verts)
    right,high = max(x for x,_,_ in verts),max(y for _,y,_ in verts)
    scale = size*.82/max(right-left,high-low)
    mx,my = (right+left)/2,(high+low)/2
    light = norm((-.40,.78,.65))
    faces = []
    for points,m in parts:
        for i in range(0,len(m.indices),3):
            a,b,c0 = m.indices[i:i+3]
            pv = [points[i] for i in (a,b,c0)]
            _,n,surface = m.vertices[a]
            pn = project(n)
            if pn[2] < .0001:
                continue
            brightness = .71 + .28 * max(0,dot(light,pn))
            tint = tuple(min(255,round(value*brightness)) for value in surface[:3])
            xy = [(round(size/2+(x-mx)*scale),round(size/2-(y-my)*scale)) for x,y,_ in pv]
            faces.append((sum(z for _,_,z in pv)/3,xy,tint))
    for _,triangle,tint in sorted(faces,key=lambda face: face[0]):
        draw.polygon(triangle,fill=(*tint,255))
    image.resize((156,156), getattr(Image, "Resampling", Image).LANCZOS).save(path,"WEBP",quality=91,method=6)


def main():
    out, thumbs = map(Path, sys.argv[1:3])
    thumbs.mkdir(parents=True,exist_ok=True)
    current = (out/"models.bin").read_bytes()
    specs = json.loads((out/"models.json").read_text())
    models = {
        code: current[offset:offset+length]
        for code,(offset,length) in specs.items()
        if code.startswith("tree")
    }
    assets = avatar_assets()
    models.update((code,mesh.encoded()) for code,mesh in assets.items())
    data, index = bytearray(), {}
    for code,mesh in models.items():
        index[code] = [len(data),len(mesh)]
        data.extend(mesh)
    (out/"models.bin").write_bytes(data)
    (out/"models.bin.gz").write_bytes(gzip.compress(data,compresslevel=7,mtime=0))
    (out/"models.json").write_text(json.dumps(index,separators=(",",":")))
    for path in (out/"thumb").glob("skin_*.webp"):
        path.unlink()
    for g in COLLECTION:
        thumbnail(thumbs/(g.code+".webp"), [assets[g.code]], yaw=pi+.14 if g.slot=="cape" else -.43)
    defaults = ["person_head_base", *(code for code in STARTER_CODES if "_cape_" not in code and "_head_" not in code)]
    thumbnail(thumbs/"person.webp", [assets[code] for code in ["person",*defaults]])
    print(f"{len(COLLECTION)} character pieces, {len(index)} meshes, {len(data):,} bytes uncompressed")


if __name__ == "__main__":
    main()
