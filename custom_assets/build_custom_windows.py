#!/usr/bin/env python3
"""
Convert wat_nhr_building_a storefront wall meshes from opaque window_parallax_interior
to real double-sided transparent industrial glass (window_generic_glass.mi).
Outputs custom .mesh.json files under westbrook_club/arch/.
"""

import copy
import json
from pathlib import Path

BASE_DIR = Path(r"N:\Mods\Cyberpunk 2077\BREW\custom_assets")
SRC_DIR = BASE_DIR / "src"
OUT_ARCH_DIR = BASE_DIR / "archive_root" / "westbrook_club" / "arch"
OUT_ARCH_DIR.mkdir(parents=True, exist_ok=True)

GLASS_MI = r"base\environment\architecture\common\windows\window_generic\textures\window_generic_glass.mi"

MESH_MAP = [
    ("wat_nhr_building_a_wall_window_w300_aa.mesh.json", "wat_nhr_building_a_wall_window_w300_glass.mesh.json"),
    ("wat_nhr_building_a_wall_window_w600_aa.mesh.json", "wat_nhr_building_a_wall_window_w600_glass.mesh.json"),
    ("wat_nhr_building_a_wall_entrance_corner_aa.mesh.json", "wat_nhr_building_a_wall_entrance_corner_glass.mesh.json"),
]


def max_handle_id(obj) -> int:
    m = 0
    if isinstance(obj, dict):
        if "HandleId" in obj:
            try:
                m = max(m, int(obj["HandleId"]))
            except (ValueError, TypeError):
                pass
        for v in obj.values():
            m = max(m, max_handle_id(v))
    elif isinstance(obj, list):
        for v in obj:
            m = max(m, max_handle_id(v))
    return m


def make_glass_mat_instance(handle_id: int, mask_opacity: float) -> dict:
    return {
        "HandleId": str(handle_id),
        "Data": {
            "$type": "CMaterialInstance",
            "audioTag": {"$type": "CName", "$storage": "string", "$value": "None"},
            "baseMaterial": {
                "DepotPath": {"$type": "ResourcePath", "$storage": "string", "$value": GLASS_MI},
                "Flags": "Default",
            },
            "cookingPlatform": "PLATFORM_None",
            "enableMask": 0,
            "metadata": None,
            "resourceVersion": 4,
            "values": [
                {"$type": "Float", "MaskOpacity": mask_opacity},
            ],
        },
    }


for src_name, dst_name in MESH_MAP:
    mesh = json.loads((SRC_DIR / src_name).read_text(encoding="utf-8"))
    rc = mesh["Data"]["RootChunk"]

    # Extract existing CMaterialInstances from localMaterialBuffer.materials (or preloadLocalMaterialInstances)
    lmb = rc.get("localMaterialBuffer") or {}
    orig_mats = lmb.get("materials") or []
    entries = rc.get("materialEntries") or []

    # Map material name -> original CMaterialInstance dict
    by_name = {}
    for e in entries:
        mname = e["name"]["$value"]
        idx = int(e["index"])
        if idx < len(orig_mats):
            by_name[mname] = copy.deepcopy(orig_mats[idx])

    assert "ml_wat_nhr_building_a_masksset" in by_name, f"Missing wall material in {src_name}"

    next_hid = max_handle_id(mesh) + 1

    # Rebuild materials cleanly in preloadLocalMaterialInstances (empty localMaterialBuffer)
    # 0: ml_wat_nhr_building_a_masksset (concrete/steel industrial wall)
    # 1: window_glass_industrial (lightly dusty industrial glass, MaskOpacity=0.45)
    # 2: window_glass_clean (cleaner clear glass, MaskOpacity=0.10)
    # 3: blue (preserved blue wall variant, if present)
    new_preload = []
    new_entries = []

    wall_mat_wrap = {"HandleId": str(next_hid), "Data": by_name["ml_wat_nhr_building_a_masksset"]}
    next_hid += 1
    new_preload.append(wall_mat_wrap)
    new_entries.append({
        "$type": "CMeshMaterialEntry",
        "index": 0,
        "isLocalInstance": 1,
        "name": {"$type": "CName", "$storage": "string", "$value": "ml_wat_nhr_building_a_masksset"},
    })

    new_preload.append(make_glass_mat_instance(next_hid, 0.45))
    next_hid += 1
    new_entries.append({
        "$type": "CMeshMaterialEntry",
        "index": 1,
        "isLocalInstance": 1,
        "name": {"$type": "CName", "$storage": "string", "$value": "window_glass_industrial"},
    })

    new_preload.append(make_glass_mat_instance(next_hid, 0.10))
    next_hid += 1
    new_entries.append({
        "$type": "CMeshMaterialEntry",
        "index": 2,
        "isLocalInstance": 1,
        "name": {"$type": "CName", "$storage": "string", "$value": "window_glass_clean"},
    })

    has_blue = "blue" in by_name
    if has_blue:
        blue_wrap = {"HandleId": str(next_hid), "Data": by_name["blue"]}
        next_hid += 1
        new_preload.append(blue_wrap)
        new_entries.append({
            "$type": "CMeshMaterialEntry",
            "index": 3,
            "isLocalInstance": 1,
            "name": {"$type": "CName", "$storage": "string", "$value": "blue"},
        })

    # Clear localMaterialBuffer so REDengine loads straight from preloadLocalMaterialInstances
    rc["localMaterialBuffer"] = {
        "$type": "meshMeshMaterialBuffer",
        "materials": [],
        "rawData": None,
        "rawDataHeaders": [],
    }
    rc["localMaterialInstances"] = []
    rc["preloadLocalMaterialInstances"] = new_preload
    rc["materialEntries"] = new_entries

    # Rebuild appearances keeping exact chunk count (6 chunks: 3 LODs x [wall, glass])
    orig_def_app = rc["appearances"][0]
    chunk_count = len(orig_def_app["Data"]["chunkMaterials"])

    def make_app(app_name: str, wall_mat: str, glass_mat: str, hid: int) -> dict:
        a = copy.deepcopy(orig_def_app)
        a["HandleId"] = str(hid)
        a["Data"]["name"]["$value"] = app_name
        a["Data"]["chunkMaterials"] = [
            {"$type": "CName", "$storage": "string", "$value": wall_mat if (i % 2 == 0) else glass_mat}
            for i in range(chunk_count)
        ]
        return a

    new_apps = []
    new_apps.append(make_app("default", "ml_wat_nhr_building_a_masksset", "window_glass_industrial", int(orig_def_app["HandleId"])))
    new_apps.append(make_app("clean_glass", "ml_wat_nhr_building_a_masksset", "window_glass_clean", next_hid))
    next_hid += 1
    if has_blue:
        new_apps.append(make_app("blue", "blue", "window_glass_industrial", next_hid))
        next_hid += 1

    rc["appearances"] = new_apps

    out_path = OUT_ARCH_DIR / dst_name
    out_path.write_text(json.dumps(mesh, indent=2), encoding="utf-8")
    print(f"Wrote {out_path.name} | chunks={chunk_count} | apps={[a['Data']['name']['$value'] for a in new_apps]}")
