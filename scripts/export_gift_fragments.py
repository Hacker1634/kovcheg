"""Export each gift as ten WebGL batches and render an actual carton fragment."""
import argparse
from collections import defaultdict
import gzip
from math import atan2, cos, sin, tau
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from PIL import Image

from build_custom_models import Mesh, cross, mul, norm, sub
from render_sweet_gifts import GIFTS, carton, mix_color, render_prints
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


def inventory_fragment(face, foil, base):
    """Add a paperboard liner and visible inked edges to a curved model section."""
    piece = Mesh()
    board = mix_color(base, foil, .44)
    inner_material = (*board, 0, 0, 0, 156, 8, 118)
    edge = (*mix_color(base, foil, .82), 0, 0, 0, 108, 30, 124)
    thickness = .020
    piece.vertices.extend(face.vertices)
    cut = len(face.vertices)
    piece.vertices.extend((sub(p, mul(n, thickness)), mul(n, -1), inner_material)
                          for p, n, _ in face.vertices)
    boundaries = defaultdict(list)

    def weld_key(index):
        return tuple(round(v, 5) for v in face.vertices[index][0])

    for start in range(0, len(face.indices), 3):
        a,b,c = face.indices[start:start + 3]
        piece.indices.extend((a,b,c, a+cut,c+cut,b+cut))
        for u,v in ((a,b),(b,c),(c,a)):
            key = tuple(sorted((weld_key(u), weld_key(v))))
            if key[0] != key[1]:
                boundaries[key].append((u,v))
    for edges in boundaries.values():
        if len(edges) != 1:
            continue
        a,b = edges[0]
        front_a, front_b = [piece.vertices[i][0] for i in (a,b)]
        back_a, back_b = [piece.vertices[i+cut][0] for i in (a,b)]
        normal = norm(cross(sub(front_a, front_b), sub(back_a, front_b)))
        edge_points = [piece.vertex(p, normal, edge) for p in (front_b,front_a,back_a,back_b)]
        piece.quad(*edge_points)

    center = tuple((min(p[i] for p,_,_ in piece.vertices)+max(p[i] for p,_,_ in piece.vertices))/2
                   for i in range(3))
    piece.vertices = [(sub(p,center),n,m) for p,n,m in piece.vertices]
    return piece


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
            body = carton(code,spec,prints[code])
            pieces = batches(body,spec[0])
            assert sum(len(piece.indices) for piece in pieces) == len(body.indices)
            blobs = [piece.encoded() for piece in pieces]
            assert all(struct.unpack_from("<H",blob,6)[0] == 1 for blob in blobs)
            radius = max(struct.unpack_from("<f",blob,8)[0] for blob in blobs)
            write_model(target/code, struct.pack("<4sHHf",b"KBOX",2,10,radius)
                        + b"".join(blob[12:] for blob in blobs))

            base,_,_,foil = spec[-1]
            fragment = inventory_fragment(pieces[0],foil,base)
            write_model(target/f"fragment-{code}",fragment.encoded())
            render_poster(studio, body, folder/f"{code}.webp", target/f"{code}.webp", 720, 636)
            render_poster(studio, fragment, folder/f"piece-{code}.webp",
                          target/f"fragment-{code}.webp", 512, 408, 1.28)
            print(f"{code}: ten pieces, {len(fragment.vertices):,} vertices in the collectible",flush=True)
        studio.ctx.release()


if __name__=="__main__":
    main()
