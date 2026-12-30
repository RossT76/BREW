#!/usr/bin/env python3
"""Generate custom multi-appearance ashtray_kitsch_custom.mesh.json and .mlsetup.json files."""

import copy
import json
from pathlib import Path

BASE_DIR = Path(r"N:\Mods\Cyberpunk 2077\BREW\custom_assets")
SRC_DIR = BASE_DIR / "src"
ARCHIVE_ROOT = BASE_DIR / "archive_root"
PROPS_DIR = ARCHIVE_ROOT / "westbrook_club" / "props"
TEX_DIR = PROPS_DIR / "textures"

PROPS_DIR.mkdir(parents=True, exist_ok=True)
TEX_DIR.mkdir(parents=True, exist_ok=True)

alu = json.loads((SRC_DIR / "aluminium_annodised.mltemplate.json").read_text(encoding="utf-8"))
alu_map = {
    cs["n"]["$value"]: tuple(cs["v"]["Elements"])
    for cs in alu["Data"]["RootChunk"]["overrides"]["colorScale"]
}

# Print darkest neutral aluminium presets for verification
neutral_dark = sorted(
    [(k, v) for k, v in alu_map.items() if max(v) < 0.10 and (max(v) - min(v)) < 0.03],
    key=lambda kv: sum(kv[1]),
)
print("Darkest neutral aluminium_annodised presets:")
for k, v in neutral_dark[:8]:
    print(f"  {k:16s} RGB=({v[0]:.4f}, {v[1]:.4f}, {v[2]:.4f})")

# Pick best darkest neutral presets if available, else fallback to e06569_null / 4c8c47_null
blk_lo = neutral_dark[0][0] if neutral_dark else "e06569_null"
blk_mid = neutral_dark[1][0] if len(neutral_dark) > 1 else blk_lo
blk_hi = neutral_dark[min(2, len(neutral_dark) - 1)][0] if neutral_dark else "4c8c47_null"

# Color palettes: (layer0_plastic, layer2_alu_rim, layer3_alu_body, layer4_alu_mid)
# Layers 6 (ash soil) and 8 (dust) remain untouched!
PALETTES = {
    "burgundy": ("92e7cf_69039f", "31f212_null",   "d9d068_null",   "519968_null"),
    "black":    ("3eaf77_69039f", blk_hi,          blk_lo,          blk_mid),
    "gold":     ("ce5e09_null",   "4070fd_4a1ed1", "171707_null",   "171707_4a1ed1"),
    "cream":    ("0b3f06_a1b637", "f0fd0a_4bc178", "d74beb_f9bfb8", "4070fd_48e702"),
    "pink":     ("1c47a3_69039f", "704385_null",   "2eeea8_null",   "2eeea8_6e0add"),
    "emerald":  ("7433b5_69039f", "005fca_null",   "321257_null",   "4bf1ba_null"),
}

# Verify every aluminium preset exists in aluminium_annodised.mltemplate
for cname, (l0, l2, l3, l4) in PALETTES.items():
    for tag, val in [("L2", l2), ("L3", l3), ("L4", l4)]:
        assert val in alu_map, f"Missing preset {val} in aluminium_annodised!"
    print(
        f"Palette {cname:10s}: L2={l2}{tuple(round(x,3) for x in alu_map[l2])} | "
        f"L3={l3}{tuple(round(x,3) for x in alu_map[l3])} | "
        f"L4={l4}{tuple(round(x,3) for x in alu_map[l4])}"
    )

# 1. Generate 6 .mlsetup.json files
base_ml = json.loads((SRC_DIR / "ml_kitsch_flower_pot_c_d.mlsetup.json").read_text(encoding="utf-8"))

mlsetup_rel_paths = {}
for cname, (l0, l2, l3, l4) in PALETTES.items():
    ml = copy.deepcopy(base_ml)
    layers = ml["Data"]["RootChunk"]["layers"]
    layers[0]["colorScale"]["$value"] = l0
    layers[1]["colorScale"]["$value"] = l0
    layers[2]["colorScale"]["$value"] = l2
    layers[3]["colorScale"]["$value"] = l3
    layers[4]["colorScale"]["$value"] = l4

    fname = f"ml_ashtray_kitsch_{cname}.mlsetup"
    out_json = TEX_DIR / f"{fname}.json"
    out_json.write_text(json.dumps(ml, indent=2), encoding="utf-8")
    mlsetup_rel_paths[cname] = f"westbrook_club\\props\\textures\\{fname}"
    print(f"Wrote {out_json}")

# 2. Generate ashtray_kitsch_custom.mesh.json with 7 appearances (default + 6 custom)
mesh = json.loads((SRC_DIR / "ashtray_kitsch_a.mesh.json").read_text(encoding="utf-8"))

# Find max existing HandleId anywhere in the JSON so new handles never collide
max_handle = 0
def walk_handles(obj):
    global max_handle
    if isinstance(obj, dict):
        if "HandleId" in obj:
            try:
                max_handle = max(max_handle, int(obj["HandleId"]))
            except (ValueError, TypeError):
                pass
        for v in obj.values():
            walk_handles(v)
    elif isinstance(obj, list):
        for v in obj:
            walk_handles(v)

walk_handles(mesh)
print(f"\nMax existing HandleId in mesh: {max_handle}")
next_handle = max_handle + 1

rc = mesh["Data"]["RootChunk"]
template_app = rc["appearances"][0]
template_mat_inst = rc["preloadLocalMaterialInstances"][1]  # index 1 = ml_kitsch_flower_pot_c_d

for cname, ml_rel in mlsetup_rel_paths.items():
    mat_name = f"ashtray_kitsch_{cname}"
    new_idx = len(rc["preloadLocalMaterialInstances"])

    # Create new CMaterialInstance pointing to our custom .mlsetup
    mat_inst = copy.deepcopy(template_mat_inst)
    mat_inst["HandleId"] = str(next_handle)
    next_handle += 1
    replaced = False
    for val in mat_inst["Data"]["values"]:
        if "MultilayerSetup" in val:
            val["MultilayerSetup"]["DepotPath"]["$value"] = ml_rel
            replaced = True
    assert replaced, "Could not find MultilayerSetup parameter in CMaterialInstance!"
    rc["preloadLocalMaterialInstances"].append(mat_inst)

    # Add CMeshMaterialEntry
    rc["materialEntries"].append({
        "$type": "CMeshMaterialEntry",
        "index": new_idx,
        "isLocalInstance": 1,
        "name": {
            "$type": "CName",
            "$storage": "string",
            "$value": mat_name,
        },
    })

    # Add meshMeshAppearance
    app = copy.deepcopy(template_app)
    app["HandleId"] = str(next_handle)
    next_handle += 1
    app["Data"]["name"]["$value"] = cname
    app["Data"]["chunkMaterials"] = [
        {"$type": "CName", "$storage": "string", "$value": "cigarette_01_mat"},
        {"$type": "CName", "$storage": "string", "$value": mat_name},
        {"$type": "CName", "$storage": "string", "$value": "cigarette_01_mat"},
        {"$type": "CName", "$storage": "string", "$value": mat_name},
    ]
    rc["appearances"].append(app)

out_mesh_json = PROPS_DIR / "ashtray_kitsch_custom.mesh.json"
out_mesh_json.write_text(json.dumps(mesh, indent=2), encoding="utf-8")
print(f"Wrote {out_mesh_json} with {len(rc['appearances'])} appearances: {[a['Data']['name']['$value'] for a in rc['appearances']]}")
