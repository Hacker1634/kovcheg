"""Render the actual Kovbox meshes with the production shader into WebP posters.

Requires NumPy, Pillow and ModernGL with a headless EGL OpenGL context.
Run with the versioned static release as the sole argument.
"""
from math import atan, sin, tan
from pathlib import Path
import os
import re
import struct
import sys

import moderngl
import numpy as np
from PIL import Image


FINISHES = {
    "bronze": (1, .34, .083), "silver": (.37, .66, 1), "gold": (1, .60, .078),
    "rainbow": (.65, .39, 1), "ice": (.075, .67, 1), "festive": (1, .12, .17),
}
SIZE = 1600
OUTPUT_SIZE = 960


def shaders(source):
    def section(name):
        return re.search(r"\b" + name + r"\s*=\s*\x60([\s\S]+?)\x60;", source)[1]

    vertex = section("VERTEX").replace("\x24{MODEL_ROTATION_GLSL}", section("MODEL_ROTATION_GLSL"))
    vertex = vertex.replace("attribute ", "in ").replace("varying ", "out ")
    fragment = section("FRAGMENT").replace("precision mediump float;", "out vec4 poster;")
    fragment = fragment.replace("varying ", "in ").replace("gl_FragColor", "poster")
    version = "#version 330 core\n"
    return version + vertex, version + fragment


def load_batches(path):
    data = memoryview(path.read_bytes())
    magic, version, count, radius = struct.unpack_from("<4sHHf", data)
    assert magic == b"KBOX" and version in (2, 3)
    offset = 12
    fields = [("position", "<i2", 3), ("normal", "i1", 3)]
    fields += [(name, "u1", 3) for name in ("base", "emission", "material")]
    if version == 3:
        fields.append(("decor", "u1", 4))
    dtype = np.dtype(fields)
    batches = []
    for _ in range(count):
        vertices, indices = struct.unpack_from("<II", data, offset)
        offset += 8
        records = np.frombuffer(data, dtype, count=vertices, offset=offset)
        offset += vertices * dtype.itemsize
        normalized = np.zeros((vertices, 19), dtype="f4")
        normalized[:, :3] = records["position"]
        normalized[:, 3:6] = records["normal"] / 127
        for start, field in zip((6, 9, 12), ("base", "emission", "material")):
            normalized[:, start:start+3] = records[field] / 255
        if version == 3:
            normalized[:, 15:19] = records["decor"] / 255
        batches.append((normalized.tobytes(), bytes(data[offset:offset+indices*2])))
        offset += indices*2
    assert offset == len(data)
    return radius, batches


def render(context, framebuffer, program, location, variant, tint):
    radius, batches = load_batches(location / f"{variant}.bin")
    framebuffer.use()
    framebuffer.clear(0, 0, 0, 0, depth=1)
    distance = radius / sin(atan(tan(.43/2) * .98)) * .985
    scale = 1 / tan(.43/2)
    near, far = .2, 60
    norm = 1 / (near - far)
    program["uProjection"].write(struct.pack(
        "<16f",scale,0,0,0,0,scale,0,0,0,0,(far+near)*norm,-1,0,0,2*far*near*norm,0,
    ))
    program["uPose"].value = (-.63, -.32, 0, 1)
    program["uPlacement"].value = (0, 0, distance)
    program["uLight"].value = .47
    program["uWhiteout"].value = 0
    program["uCoreGlow"].value = .57
    program["uCharacter"].value = 0
    program["uGroundShadow"].value = False
    program["uGarlandLight"].value = (.9, .8)
    program["uInnerLight"].value = tint
    program["uRainbow"].value = variant == "rainbow"
    program["uPanelCenterY"].value = -.165 if variant == "festive" else 0
    for values, faces in batches:
        vbo, ibo = context.buffer(values), context.buffer(faces)
        vao = context.vertex_array(program, [
            (vbo, "3f 3f 3f 3f 3f 4f", "aPosition", "aNormal", "aColor", "aEmission", "aMaterial", "aDecorLight"),
        ], ibo, index_element_size=2)
        vao.render()
        vao.release()
        ibo.release()
        vbo.release()

    # The shader targets a premultiplied canvas. Convert to straight color
    # before encoding, so the edges look correct on either app theme.
    data = np.frombuffer(framebuffer.read(components=4,alignment=1), dtype="u1").reshape(SIZE,SIZE,4)[::-1].copy()
    alpha = data[:,:,3]
    for channel in range(3):
        values = data[:,:,channel].astype("f4") * 255
        data[:,:,channel] = np.clip(values / np.maximum(alpha,1),0,255).astype("u1")
    image = Image.fromarray(data,"RGBA")
    scaler = getattr(Image,"Resampling",Image)
    output = image.resize((OUTPUT_SIZE,OUTPUT_SIZE),scaler.LANCZOS)
    bounds = output.getchannel("A").getbbox()
    if bounds is None or min(bounds[:2]) < 7 or max(bounds[2:]) > OUTPUT_SIZE-7:
        raise ValueError(f"{variant} clipped in render: {bounds}")
    center = Image.new("RGBA",output.size)
    subject = output.crop(bounds)
    center.paste(subject,((OUTPUT_SIZE-subject.width)//2,(OUTPUT_SIZE-subject.height)//2))
    center.save(location / f"{variant}-still.webp",quality=94,method=6)
    print(f"{variant}, {OUTPUT_SIZE}px, bounds {bounds}",flush=True)


def main(folder):
    source=(folder / "games" / "kovbox-view.js").read_text()
    params={"backend":"egl"}
    if os.environ.get("KOVBOX_LIBEGL"):
        params["libegl"]=os.environ["KOVBOX_LIBEGL"]
    context=moderngl.create_standalone_context(**params)
    vertex,fragment=shaders(source)
    program=context.program(vertex_shader=vertex,fragment_shader=fragment)
    context.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
    framebuffer=context.simple_framebuffer((SIZE,SIZE),components=4)
    for variant,tint in FINISHES.items():
        render(context,framebuffer,program,folder/"media"/"kovboxes",variant,tint)
    framebuffer.release()
    program.release()
    context.release()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
