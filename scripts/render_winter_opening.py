"""Animate the original winter cover into silent, looping FHD shots."""
import argparse
import os
from pathlib import Path
import subprocess

import moderngl
import numpy as np
from PIL import Image, ImageOps

FPS, SECONDS = 30, 8
RESAMPLING = getattr(Image, "Resampling", Image)
GLSL = "#version 330 core\n"
PLATE_VERTEX = """
out vec2 uv;
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  uv = vec2(p.x, 1.-p.y);
  gl_Position = vec4(p*2.-1.,0.,1.);
}
"""
PLATE_FRAGMENT = """
in vec2 uv;
out vec4 frag;
uniform sampler2D plate;
uniform sampler2D clouds;
uniform float time;
uniform bool portrait;

void main() {
  float loop = time * 6.2831853;
  float forestEnd = portrait ? .53 : .50;
  float forestStart = portrait ? .045 : -.15;
  float crown = smoothstep(forestStart,forestStart+.09,uv.y)
    * (1.-smoothstep(forestEnd-.19,forestEnd,uv.y));
  // The cover art stays registered everywhere except within the canopy.
  float chest = smoothstep(.91,1.22,length((uv-vec2(.49,portrait ? .467 : .445))
    /vec2(portrait ? .30 : .175,portrait ? .145 : .21)));
  vec2 drift = vec2(sin(loop + uv.x*9. + uv.y*3.) +
    .38*sin(loop*2. - uv.x*16. + uv.y*10.), .22*sin(loop - uv.x*13.));
  vec3 base = texture(plate,uv + drift * crown * chest * vec2(portrait ? .0100 : .0082,.0027)).rgb;
  float cloudA = texture(clouds,vec2(uv.x*1.35 - time,uv.y * 2.4 + .04)).r;
  float cloudB = texture(clouds,vec2(uv.x*1.84 - time + .37,uv.y * 3.2 + .61)).r;
  float sky = 1. - smoothstep(portrait ? .14 : .06,portrait ? .38 : .32,uv.y);
  float veil = smoothstep(.34,.73,cloudA*.70+cloudB*.30) * sky * .36;
  base = mix(base,vec3(.18,.255,.34),veil);
  vec2 fromLight = (uv - vec2(.49,portrait ? .52 : .51))
    / vec2(portrait ? .32 : .20,.235);
  float spill = exp(-2.2 * dot(fromLight,fromLight));
  base += spill * vec3(.022,.048,.077) * (.66 + .15*cos(loop));
  frag = vec4(base,1.);
}
"""

SNOW_VERTEX = """
in vec4 motion;
in vec4 style;
uniform float time;
uniform bool portrait;
out vec4 coloring;

void main() {
  float loop = time * 6.2831853;
  float depth = style.x;
  float progress = fract(motion.z+time*style.w);
  float fall = motion.w;
  float x = fract(motion.x + .125 + (progress-.5)*fall*(.23+.72*depth) +
    sin(loop+style.y)*(.003+.04*depth)) * 1.22 - .11;
  float y = motion.y + (progress-.5)*fall;
  gl_Position = vec4(x*2.-1.,1.-y*2.,0.,1.);
  gl_PointSize = (1.7 + depth*depth*17. + style.z*2.) * (portrait ? 1.13 : 1.);
  float alpha = (.27+.5*style.z) * (.41+.59*depth);
  alpha *= smoothstep(0.,.095,progress) * (1.-smoothstep(.885,1.,progress));
  float lightDist = length(vec2((x-.49)*(portrait ? 1. : 1.6), y-.52));
  coloring = vec4(vec3(.62,.79,.96) + .21*exp(-lightDist*7.),alpha);
}
"""

SNOW_FRAGMENT = """
in vec4 coloring;
out vec4 frag;
void main() {
  vec2 point = gl_PointCoord-.5;
  point.x += .27*point.y;
  float distance = length(point*vec2(1.34,.88));
  float soft = exp(-distance*distance*20.)*(1.-smoothstep(.36,.50,distance));
  frag = vec4(coloring.rgb,coloring.a*soft);
}
"""


def cloud_texture(context):
    random = np.random.default_rng(411)
    texture = np.zeros((256,256), dtype=np.float32)
    for count, weight in ((5,.48),(10,.26),(22,.15),(45,.08),(76,.03)):
        tile = random.random((count,count))
        image = Image.fromarray(np.uint8(np.tile(tile,(3,3))*255))
        pixels = np.asarray(image.resize((768,768),RESAMPLING.BICUBIC))
        texture += weight * pixels[256:512,256:512]
    return context.texture((256,256),1,np.uint8(texture).tobytes())


def render(context, source, output, portrait):
    width, height = (1080,1920) if portrait else (1920,1080)
    background = ImageOps.fit(Image.open(source).convert("RGB"), (width,height), RESAMPLING.LANCZOS)
    tex = context.texture((width,height),3,background.tobytes())
    tex.repeat_x = tex.repeat_y = False
    clouds = cloud_texture(context)
    program = context.program(vertex_shader=GLSL+PLATE_VERTEX,fragment_shader=GLSL+PLATE_FRAGMENT)
    program["plate"].value = 0
    program["clouds"].value = 1
    program["portrait"].value = portrait
    plate = context.vertex_array(program,[])
    random = np.random.default_rng(31240 if portrait else 31241)
    count = 465 if portrait else 575
    depth = random.random(count)**2.4
    style = random.random((count,8)).astype("f4")
    style[:,1] = style[:,1]*1.17-.08
    style[:,3] = .13 + .91 * depth
    style[:,4] = depth
    style[:,5] *= 6.2831853
    style[:,7] = np.where((depth<.18) & (style[:,2]>.5),2,1)
    snow_buffer = context.buffer(style.tobytes())
    snowfall = context.program(vertex_shader=GLSL+SNOW_VERTEX,fragment_shader=GLSL+SNOW_FRAGMENT)
    snowfall["portrait"].value = portrait
    flakes = context.vertex_array(snowfall,[(snow_buffer,"4f 4f","motion","style")])
    framebuffer = context.simple_framebuffer((width,height),components=3)
    framebuffer.use()
    context.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
    tex.use(0)
    clouds.use(1)

    ffmpeg = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{width}x{height}",
        "-framerate", str(FPS), "-i", "-", "-vf", "vflip,scale=out_color_matrix=bt709",
        "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "medium", "-threads", "1",
        "-crf", "16", "-maxrate", "4500k", "-bufsize", "9000k", "-movflags", "+faststart",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(output),
    ]
    with subprocess.Popen(ffmpeg, stdin=subprocess.PIPE) as encoder:
        for i in range(FPS*SECONDS):
            time = i/(FPS*SECONDS)
            context.disable(moderngl.BLEND)
            program["time"].value = time
            plate.render(mode=moderngl.TRIANGLES,vertices=3)
            context.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
            snowfall["time"].value = time
            flakes.render(mode=moderngl.POINTS)
            encoder.stdin.write(framebuffer.read(components=3,alignment=1))
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError(f"Encoding failed for {output}")
    for obj in (framebuffer, flakes, snowfall, snow_buffer, plate, program, clouds, tex):
        obj.release()
    print(output, output.stat().st_size, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    settings = {"backend": "egl"}
    if os.environ.get("KOVBOX_LIBEGL"):
        settings["libegl"] = os.environ["KOVBOX_LIBEGL"]
    context = moderngl.create_standalone_context(**settings)
    for name in ("phone","wide"):
        render(context,args.source/f"{name}.webp",args.output/f"{name}.mp4",name=="phone")
    context.release()


if __name__ == "__main__":
    main()
