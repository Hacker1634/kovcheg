"""Export each gift as ten WebGL batches and render an actual carton fragment."""
import argparse
import gzip
from math import atan2, cos, sin, tau
from pathlib import Path
from random import Random
import struct
from tempfile import TemporaryDirectory

from PIL import Image

from build_custom_models import Mesh, cross, mul, norm, sub
from render_sweet_gifts import GIFTS, artwork, carton, mix_color, render_prints
from render_winter_wheel import LANCZOS, Renderer


def batches(mesh, dimensions):
    """Split the original triangles into two staggered rings of five sections."""
    width, height, depth = dimensions
    sectors = [Mesh() for _ in range(10)]
    remap = [{} for _ in sectors]
    for base in range(0, len(mesh.indices), 3):
        triangle = mesh.indices[base:base + 3]
        x, y, z = (sum(mesh.vertices[i][0][axis] for i in triangle) / 3 for axis in range(3))
        angle = atan2(z / depth, x / width)
        top = y > height * (.27 + .018 * sin(3 * angle))
        sector = int(((angle + (.24 if top else 0)) % tau) * 5 / tau)
        index = sector + (5 if top else 0)
        piece, known = sectors[index], remap[index]
        for vertex in triangle:
            if vertex not in known:
                known[vertex] = piece.vertex(*mesh.vertices[vertex])
            piece.indices.append(known[vertex])
    return sectors


def torn_fragment(code, spec, front):
    """Sample gift ink onto a slightly creased sheet with a torn paperboard edge."""
    base,_,_,foil=spec[-1]
    texture=artwork(code,"front",spec[-1],front)
    size=texture.width
    rnd=Random(620+sum(map(ord,code)))
    roughness=[rnd.uniform(-.023,.023) for _ in range(72)]
    outline=[]
    for i,rough in enumerate(roughness):
        angle=i*tau/len(roughness)
        c,s=cos(angle),sin(angle)
        rect=(abs(c/.45)**6+abs(s/.31)**6)**(-1/6)
        tears=sum(depth*max(0,1-min(abs(i-center),72-abs(i-center))/span)
                  for center,span,depth in ((4,4,.075),(15,5,.12),(38,4,.068),(54,4,.10),(67,3,.066)))
        radius=rect+rough+.033*sin(angle*3+.8)+.030*sin(angle*5+2.1)-tears
        x=radius*c+.031*sin(angle*3)
        y=radius*s+.024*cos(angle*2)
        outline.append((x,y))
    crop={"classic":(.38,.47),"chocolate":(.53,.43),"snacks":(.57,.48),"large":(.46,.51)}[code]
    mesh=Mesh()
    thickness=.017
    rings=33
    count=len(outline)
    board=mix_color("#997449","#e6cc9c",.62)
    reverse=(*board,0,0,0,204,3,118)

    def form(x,y):
        return .12*x*x-.21*y*y+.065*sin(x*6+y*4)+.065*abs(x+.37*y-.16)

    def stamp(x,y,i):
        u=max(0,min(size-1,int((crop[0]+x*.85)*size)))
        v=max(0,min(size-1,int((crop[1]-y*.90)*size)))
        tex=texture.getpixel((u,v))
        if i==rings:
            tex=mix_color(tex,board,.52)
        return (*tex,0,0,0,128,26,125)

    def vertex(x,y,i,back):
        delta=.001
        n=norm(((form(x-delta,y)-form(x+delta,y))/(2*delta),
                (form(x,y-delta)-form(x,y+delta))/(2*delta),1))
        z=form(x,y)-thickness*back
        return mesh.vertex((x,y,z),mul(n,-1 if back else 1),reverse if back else stamp(x,y,i))

    for back in (False,True):
        center=vertex(0,0,0,back)
        for i in range(1,rings+1):
            t=i/rings
            for x,y in outline:
                vertex(t*x,t*y,i,back)
        for j in range(count):
            nxt=(j+1)%count
            tri=(center,center+1+j,center+1+nxt)
            mesh.indices.extend(tri[::-1] if back else tri)
        for i in range(1,rings):
            k=center+1+(i-1)*count
            for j in range(count):
                nxt=(j+1)%count
                quad=(k+j,k+count+j,k+count+nxt,k+nxt)
                mesh.quad(*(quad[::-1] if back else quad))
    front_edge=1+(rings-1)*count
    back_edge=front_edge+1+rings*count
    for j in range(count):
        nxt=(j+1)%count
        a,b=(mesh.vertices[front_edge+k][0] for k in (j,nxt))
        c,d=(mesh.vertices[back_edge+k][0] for k in (nxt,j))
        normal=norm(cross(sub(c,a),sub(b,a)))
        fiber=(*mix_color("#8f633d","#e9d4af",rnd.uniform(.38,.90)),0,0,0,209,0,116)
        mesh.quad(*(mesh.vertex(pos,normal,fiber) for pos in (b,a,d,c)))
    return mesh


def write_model(path, data):
    for suffix, payload in ((".bin",data), (".bin.gz",gzip.compress(data,compresslevel=7,mtime=0))):
        target = path.with_suffix(suffix)
        temporary = target.with_suffix(target.suffix + ".next")
        temporary.write_bytes(payload)
        temporary.replace(target)


def render_poster(studio, mesh, temp, destination, canvas_size, crop_size, scale=1):
    studio.render(mesh,temp,1420,(-.58,.26,0,scale))
    image=Image.open(temp).convert("RGBA")
    crop=image.crop(image.getchannel("A").getbbox())
    crop.thumbnail((crop_size,crop_size),LANCZOS)
    poster=Image.new("RGBA",(canvas_size,canvas_size))
    poster.paste(crop,((canvas_size-crop.width)//2,(canvas_size-crop.height)//2))
    updated=destination.with_suffix(".next.webp")
    poster.save(updated,quality=95,method=6)
    updated.replace(destination)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("release", type=Path)
    parser.add_argument("--gift", choices=GIFTS, action="append", help="Render only the selected gift types")
    parser.add_argument("--fragments-only", action="store_true", help="Leave intact cartons and assembly pieces as they are")
    args = parser.parse_args()
    codes = args.gift or GIFTS
    target = args.release/"media"/"sweet-gifts"
    source = (args.release/"games"/"kovbox-view.js").read_text()
    with TemporaryDirectory() as working:
        folder = Path(working)
        studio = Renderer(source,folder)
        prints = render_prints(studio, folder, codes)
        for code in codes:
            spec = GIFTS[code]
            if not args.fragments_only:
                body = carton(code,spec,prints[code])
                pieces = batches(body,spec[0])
                assert sum(len(piece.indices) for piece in pieces) == len(body.indices)
                blobs = [piece.encoded() for piece in pieces]
                assert all(struct.unpack_from("<H",blob,6)[0] == 1 for blob in blobs)
                radius = max(struct.unpack_from("<f",blob,8)[0] for blob in blobs)
                write_model(target/code, struct.pack("<4sHHf",b"KBOX",2,10,radius)
                            + b"".join(blob[12:] for blob in blobs))
                render_poster(studio, body, folder/f"{code}.webp", target/f"{code}.webp", 720, 636)
            fragment = torn_fragment(code,spec,prints[code])
            write_model(target/f"fragment-{code}",fragment.encoded())
            render_poster(studio, fragment, folder/f"piece-{code}.webp",
                          target/f"fragment-{code}.webp", 512, 408, 1.65)
            print(f"{code}: {len(fragment.vertices):,} vertices in the torn collectible",flush=True)
        studio.ctx.release()


if __name__=="__main__":
    main()
