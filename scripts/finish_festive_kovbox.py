"""Apply the original K crest to the underside of the festive box mesh."""
import gzip
from math import sqrt
from pathlib import Path
import struct
import sys


HEADER = struct.Struct("<4sHHf")
BATCH = struct.Struct("<II")
VERTEX = struct.Struct("<3h3b9B")
TRIANGLE = struct.Struct("<3H")
SOURCE_COLORS = {
    (255, 226, 170), (255, 225, 171), (246, 204, 146), (216, 152, 109),
    (112, 37, 37), (99, 19, 32),
}


def crest_triangles(mesh, count):
    offset = HEADER.size
    for _ in range(count):
        vertices, indices = BATCH.unpack_from(mesh, offset)
        offset += BATCH.size
        end = offset + vertices * VERTEX.size
        points = tuple(VERTEX.iter_unpack(mesh[offset:end]))
        offset = end + indices * 2
        for indices in TRIANGLE.iter_unpack(mesh[end:offset]):
            triangle = tuple(points[index] for index in indices)
            if all(
                abs(x) < 6200 and -7370 < y < 4600 and z >= 8620
                and (r, g, b) in SOURCE_COLORS
                for x, y, z, nx, ny, nz, r, g, b, *_ in triangle
            ):
                yield triangle


def place_crest(triangles):
    points = {p for tri in triangles for p in tri}
    center_x, center_y = [
        (min(p[axis] for p in points)+max(p[axis] for p in points)) / 2
        for axis in (0, 1)
    ]
    start = min(p[2] for p in points)
    vertices = bytearray()
    indices = bytearray()
    lookup = {}
    for tri in triangles:
        corners = []
        for vertex in tri:
            if vertex not in lookup:
                x, y, z, nx, ny, nz, *material = vertex
                normal = (nx / .90, -nz / .74, ny / .90)
                length = max(1e-6,sqrt(sum(v*v for v in normal)))
                normal = [round(channel * 127 / length) for channel in normal]
                placed = (round((x-center_x)*.90), round(-1.136*8192-(z-start)*.74), round((y-center_y)*.90))
                if placed[1] < round(-1.311*8192):
                    raise ValueError("Crest protrudes beyond the feet of the box")
                lookup[vertex] = len(lookup)
                vertices.extend(VERTEX.pack(*placed,*normal,*material))
            corners.append(lookup[vertex])
        indices.extend(TRIANGLE.pack(*corners))
    return BATCH.pack(len(lookup),len(triangles)*3) + vertices + indices


def finish(source, target):
    mesh = source.read_bytes()
    magic, version, batches, radius = HEADER.unpack_from(mesh)
    if magic != b"KBOX" or version != 2 or batches != 2:
        raise ValueError("Expected the original festive mesh")
    triangles = tuple(crest_triangles(mesh,batches))
    if not 220 <= len(triangles) <= 3500:
        raise ValueError(f"Unexpected crest geometry ({len(triangles)} triangles)")
    built = HEADER.pack(magic, version, batches+1, radius) + mesh[HEADER.size:] + place_crest(triangles)
    target.write_bytes(built)
    target.with_suffix(".bin.gz").write_bytes(gzip.compress(built,compresslevel=9,mtime=0))
    print(f"Festive underside: {len(triangles)} original crest triangles")


if __name__ == "__main__":
    finish(Path(sys.argv[1]),Path(sys.argv[2]))
