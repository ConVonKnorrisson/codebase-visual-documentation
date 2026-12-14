"""Binary glTF 2.0 in meters per scene unit, with Y up."""

import json
from pathlib import Path
from struct import pack

from .geometry import triangles
from .render import rgb


def glb(part, path=None):
    if not part.meshes:
        raise ValueError("Empty assembly")
    doc = {
        "asset": {"version": "2.0", "generator": "Illustrastra"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(part.meshes)))}],
        "nodes": [],
        "meshes": [],
        "materials": [],
        "bufferViews": [],
        "accessors": [],
    }
    blob = bytearray()

    def accessor(data, target, dtype, kind, count, **kw):
        index = len(doc["accessors"])
        doc["bufferViews"].append(
            {
                "buffer": 0,
                "byteOffset": len(blob),
                "byteLength": len(data),
                "target": target,
            }
        )
        blob.extend(data)
        doc["accessors"].append(
            dict(bufferView=index, componentType=dtype, count=count, type=kind, **kw)
        )
        return index

    def linear(channel):
        c = channel / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    materials = {}
    for i, m in enumerate(part.meshes):
        vertices = [(x, z, -y) for x, y, z in m.vertices]
        coords = b"".join(pack("<3f", *p) for p in vertices)
        pos = accessor(
            coords,
            34962,
            5126,
            "VEC3",
            len(vertices),
            min=list(map(min, zip(*vertices))),
            max=list(map(max, zip(*vertices))),
        )
        indices = b"".join(pack("<3I", *t) for t in triangles(m))
        ids = accessor(indices, 34963, 5125, "SCALAR", len(indices) // 4)
        if m.color not in materials:
            materials[m.color] = len(materials)
            doc["materials"].append(
                {
                    "doubleSided": True,
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [*map(linear, rgb(m.color)), 1],
                        "metallicFactor": 0,
                        "roughnessFactor": 0.55,
                    },
                }
            )
        doc["meshes"].append(
            {
                "primitives": [
                    {
                        "attributes": {"POSITION": pos},
                        "indices": ids,
                        "material": materials[m.color],
                    }
                ]
            }
        )
        doc["nodes"].append({"name": m.name, "mesh": i})
    doc["buffers"] = [{"byteLength": len(blob)}]
    header = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    data = (
        pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(blob), len(header), b"JSON")
        + header
        + pack("<I4s", len(blob), b"BIN\0")
        + blob
    )
    if path:
        Path(path).write_bytes(data)
    return data
