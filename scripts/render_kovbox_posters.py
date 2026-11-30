"""Render store and inventory art from the same Kovbox meshes as the 3D viewer.

Requires NumPy, Pillow, and ModernGL with a headless EGL context.
Use --studies to build lighting and camera contact sheets from the Ice model.
"""
import argparse
from itertools import product
from math import atan, cos, sin, tan
from pathlib import Path
import os
import re
import struct

import moderngl
import numpy as np
from PIL import Image, ImageDraw


FINISHES = {
    "bronze": (1, .34, .083), "silver": (.37, .66, 1), "gold": (1, .60, .078),
    "rainbow": (.65, .39, 1), "ice": (.075, .67, 1), "festive": (1, .12, .17),
}
OUTPUT_SIZE = 1280
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
VERSION = "#version 330 core\n"

# Direction and color of the broad key, followed by key, fill, and rim strengths.
LIGHTING = (
    ("Neutral daylight", (-.48, .73, .49), (1., .96, .90), (1.12, .43, .35)),
    ("Polar studio", (-.61, .64, .52), (.89, .96, 1.), (1.26, .40, .53)),
    ("Cool cinematic", (-.57, .74, .36), (1., .94, .86), (1.31, .29, .58)),
    ("Soft warm key", (-.40, .77, .49), (1., .86, .72), (1.09, .56, .31)),
)
STUDIES = [
    (light, (yaw, pitch, 0, 1))
    for light in LIGHTING
    for pitch, yaw in product((.24, .28, .32, .37, .42), (-.77, -.69, -.62, -.55, -.48))
]

DEPTH_VERTEX = """
in vec3 aPosition;
uniform mat4 uStudioProject;
void main() {
  gl_Position = uStudioProject * vec4(aPosition / 8192., 1.);
}
"""
STUDIO_LIGHT = """
uniform mat4 uStudioProject;
uniform sampler2D uStudioDepth;
uniform vec3 uStudioKey;
uniform vec3 uStudioColor;
uniform vec3 uStudioStrength;
float shadowAt(vec3 local, float facing) {
  vec4 clip = uStudioProject * vec4(local, 1.);
  vec3 point = clip.xyz * .5 + .5;
  vec2 taps[12] = vec2[12](
    vec2(-.41,-.36), vec2(.32,-.80), vec2(.11,.36), vec2(-.78,.49),
    vec2(.81,-.18), vec2(-.74,-.59), vec2(.29,.89), vec2(-.16,-.88),
    vec2(.70,.56), vec2(-.32,.71), vec2(.37,-.18), vec2(-.85,.02));
  float bias = .00045 + .00155 * (1. - facing);
  float open = 0.;
  for (int i = 0; i < 12; ++i) {
    float depth = texture(uStudioDepth, point.xy + taps[i] * .0068).r;
    open += smoothstep(-.00032, .00032, depth - (point.z - bias));
  }
  return open / 12.;
}
float grain(vec3 p) {
  vec3 cell = floor(p);
  vec3 blend = smoothstep(vec3(0.), vec3(1.), fract(p));
  vec4 low = vec4(
    dot(cell,vec3(127.1,311.7,74.7)), dot(cell+vec3(1,0,0),vec3(127.1,311.7,74.7)),
    dot(cell+vec3(0,1,0),vec3(127.1,311.7,74.7)), dot(cell+vec3(1,1,0),vec3(127.1,311.7,74.7)));
  vec4 a = fract(sin(low) * 43758.5453);
  vec4 b = fract(sin(low + 74.7) * 43758.5453);
  vec4 values = mix(a, b, blend.z);
  return mix(mix(values.x, values.y, blend.x), mix(values.z, values.w, blend.x), blend.y);
}
"""


def shaders(source):
    def section(name):
        return re.search(r"\b" + name + r"\s*=\s*\x60([\s\S]+?)\x60;", source)[1]

    vertex = section("VERTEX").replace("\x24{MODEL_ROTATION_GLSL}", section("MODEL_ROTATION_GLSL"))
    vertex = vertex.replace("attribute ", "in ").replace("varying ", "out ")
    fragment = section("FRAGMENT").replace("precision mediump float;", "out vec4 poster;" + STUDIO_LIGHT)
    fragment = fragment.replace("varying ", "in ").replace("gl_FragColor", "poster")
    changes = (
        ("vec3 key = vec3(-.46,.64,.615);", "vec3 key = uStudioKey;"),
        ("vec3 warm = vec3(1.,.84,.64);", "vec3 warm = uStudioColor;"),
        ("vec3 direct = warm * (keyLight * 1.08) + cool * (fillLight * .55 + rimLight * .30);",
         """float visibility = shadowAt(vLocal, keyLight);
            float frost = smoothstep(.40,.71,rough) * (1. - smoothstep(.05,.28,metal))
              * smoothstep(.39,.78,luminance);
            float crystalGrain = .69 * grain(vLocal * 76.) + .31 * grain(vLocal * 153. + 18.);
            base *= 1. + (crystalGrain - .5) * .19 * frost;
            vec3 direct = warm * (keyLight * mix(.20,1.,visibility) * uStudioStrength.x)
              + cool * (fillLight * uStudioStrength.y + rimLight * uStudioStrength.z);"""),
        ("vec3 color = base * diffuse * (1. - metal * .20) + fresnel * studio * mix(.25, 1., occlusion);",
         """vec3 color = base * diffuse * (1. - metal * .20)
              + fresnel * studio * mix(.25, 1., occlusion) * mix(.74,1.,visibility);
            color += cool * rimLight * fresnel * (.33 + .64 * metal) * uStudioStrength.z;"""),
        ("vec3 glassColor = coloredPlate * (.94 + .088 * keyLight + .048 * fillLight) + reflection * occluded;",
         """float glassLight = .86 + .078 * keyLight * visibility + .053 * fillLight + .039 * rimLight;
            vec3 glassColor = coloredPlate * glassLight
              + reflection * occluded * mix(.86,1.14,visibility);
            glassColor += reflectionTint * lip * .13 * rimLight;"""),
    )
    for previous, studio in changes:
        if previous not in fragment:
            raise ValueError("The production shader changed near " + previous)
        fragment = fragment.replace(previous, studio)
    return VERSION + vertex, VERSION + fragment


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


def unit(vector):
    return np.asarray(vector) / np.linalg.norm(vector)


def light_matrix(pose, key, radius):
    yaw, pitch, _, _ = pose
    rotation_y = np.array(((cos(yaw),0,sin(yaw)), (0,1,0), (-sin(yaw),0,cos(yaw))))
    rotation_x = np.array(((1,0,0), (0,cos(pitch),-sin(pitch)), (0,sin(pitch),cos(pitch))))
    direction = (rotation_x @ rotation_y).T @ key
    right = unit(np.cross((0,1,0), direction))
    up = np.cross(direction, right)
    # Center the orthographic shadow volume on the model, with depth
    # increasing as points get farther from the key.
    extent = radius * 1.07
    matrix = np.eye(4, dtype="f4")
    matrix[0,:3] = right / extent
    matrix[1,:3] = up / extent
    matrix[2,:3] = -direction / extent
    return matrix.T.tobytes()


class Studio:
    def __init__(self, source, size, shadow_size):
        params = {"backend": "egl"}
        if os.environ.get("KOVBOX_LIBEGL"):
            params["libegl"] = os.environ["KOVBOX_LIBEGL"]
        self.context = moderngl.create_standalone_context(**params)
        context = self.context
        vertex, fragment = shaders(source)
        self.program = context.program(vertex_shader=vertex, fragment_shader=fragment)
        self.depth_program = context.program(vertex_shader=VERSION + DEPTH_VERTEX)
        self.size = size
        self.framebuffer = context.simple_framebuffer((size, size), components=4)
        self.shadow = context.depth_texture((shadow_size, shadow_size))
        self.shadow.compare_func = ""
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.shadow.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.depth = context.framebuffer(depth_attachment=self.shadow)
        context.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        scale = 1 / tan(.43 / 2)
        near, far = .2, 60
        norm = 1 / (near - far)
        self.program["uProjection"].write(struct.pack(
            "<16f", scale,0,0,0, 0,scale,0,0, 0,0,(far+near)*norm,-1, 0,0,2*far*near*norm,0,
        ))

    def set_model(self, folder, variant):
        radius, batches = load_batches(folder / f"{variant}.bin")
        self.radius = radius
        self.batches = []
        program = self.program
        program["uPlacement"].value = (0, 0, radius / sin(atan(tan(.43/2)*.98)) * 1.10)
        program["uLight"].value = .37
        program["uWhiteout"].value = 0
        program["uCoreGlow"].value = .57
        program["uCharacter"].value = 0
        program["uGroundShadow"].value = False
        program["uGarlandLight"].value = (.94, .82)
        program["uInnerLight"].value = FINISHES[variant]
        program["uRainbow"].value = variant == "rainbow"
        program["uPanelCenterY"].value = -.165 if variant == "festive" else 0
        for values, faces in batches:
            vbo, ibo = self.context.buffer(values), self.context.buffer(faces)
            beauty = self.context.vertex_array(program, [
                (vbo, "3f 3f 3f 3f 3f 4f", "aPosition", "aNormal", "aColor", "aEmission", "aMaterial", "aDecorLight"),
            ], ibo, index_element_size=2)
            depth = self.context.vertex_array(self.depth_program, [
                (vbo, "3f 64x", "aPosition"),
            ], ibo, index_element_size=2)
            self.batches.append((beauty, depth, vbo, ibo))

    def release_model(self):
        for batch in self.batches:
            for resource in batch:
                resource.release()
        self.batches.clear()

    def render(self, light, pose, output_size):
        _, direction, tint, strengths = light
        key = unit(direction)
        projection = light_matrix(pose, key, self.radius)
        self.depth.use()
        self.depth.clear(depth=1)
        self.depth_program["uStudioProject"].write(projection)
        for _, geometry, _, _ in self.batches:
            geometry.render()

        self.framebuffer.use()
        self.framebuffer.clear(0, 0, 0, 0, depth=1)
        self.shadow.use(0)
        self.program["uStudioDepth"].value = 0
        self.program["uStudioProject"].write(projection)
        self.program["uPose"].value = pose
        self.program["uStudioKey"].value = tuple(key)
        self.program["uStudioColor"].value = tint
        self.program["uStudioStrength"].value = strengths
        for geometry, _, _, _ in self.batches:
            geometry.render()

        # The production shader emits premultiplied RGB. Convert before
        # resizing and encoding so the thumbnail composites on either theme.
        data = np.frombuffer(self.framebuffer.read(components=4, alignment=1), dtype="u1")
        data = data.reshape(self.size, self.size, 4)[::-1].copy()
        alpha = np.maximum(data[:,:,3], 1)
        for channel in range(3):
            data[:,:,channel] = np.clip(data[:,:,channel].astype("f4") * 255 / alpha, 0, 255)
        image = Image.fromarray(data, "RGBA")
        bounds = image.getchannel("A").getbbox()
        if bounds is None or min(bounds[:2]) < 2 or max(bounds[2:]) > self.size - 2:
            raise ValueError(f"The model exceeds the studio frame: {bounds}")
        subject = image.crop(bounds)
        factor = output_size * .94 / max(subject.size)
        subject = subject.resize(tuple(round(dimension * factor) for dimension in subject.size), RESAMPLE)
        output = Image.new("RGBA", (output_size, output_size))
        output.paste(subject, ((output_size-subject.width)//2, (output_size-subject.height)//2))
        return output

    def close(self):
        for resource in (self.depth, self.shadow, self.framebuffer, self.depth_program, self.program, self.context):
            resource.release()


def make_studies(studio, folder, target):
    studio.set_model(folder, "ice")
    target.mkdir(parents=True, exist_ok=True)
    cell = 174
    for group, light in enumerate(LIGHTING):
        sheet = Image.new("RGB", (cell * 5, cell * 5 + 26), (16, 28, 48))
        labels = ImageDraw.Draw(sheet)
        labels.text((12, 8), light[0], fill=(226,239,255))
        for index in range(25):
            number = group * 25 + index
            _, pose = STUDIES[number]
            x, y = (index % 5)*cell, 26 + (index//5)*cell
            labels.rectangle((x+2, y+2, x+cell-3, y+cell-3), fill=(28, 51, 81))
            image = studio.render(light, pose, cell-22)
            sheet.paste(image, (x+11, y+2), image)
            labels.text((x+8, y+cell-16), f"{number+1:02d}   {pose[0]:+.2f} / {pose[1]:.2f}", fill=(220,235,251))
        sheet.save(target / f"study-{group+1}.webp", quality=93, method=6)
        print(f"Studies {group*25+1}–{group*25+25}: {light[0]}", flush=True)
    studio.release_model()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("release", type=Path)
    parser.add_argument("--studies", type=Path, help="Save the 100 candidates to four contact sheets")
    parser.add_argument("--selection", type=int, choices=range(1, 101), default=68, metavar="1–100")
    options = parser.parse_args()
    source = (options.release / "games" / "kovbox-view.js").read_text()
    folder = options.release / "media" / "kovboxes"
    studio = Studio(source, 272 if options.studies else 2304, 512 if options.studies else 1536)
    if options.studies:
        make_studies(studio, folder, options.studies)
    else:
        light, pose = STUDIES[options.selection-1]
        print(f"Studio {options.selection}: {light[0]}, yaw {pose[0]}, pitch {pose[1]}", flush=True)
        for variant in FINISHES:
            studio.set_model(folder, variant)
            image = studio.render(light, pose, OUTPUT_SIZE)
            path = folder / f"{variant}-still.webp"
            image.save(path, quality=94, method=6)
            print(f"{variant}: {image.width}px, {path.stat().st_size // 1024} KiB", flush=True)
            studio.release_model()
    studio.close()


if __name__ == "__main__":
    main()
