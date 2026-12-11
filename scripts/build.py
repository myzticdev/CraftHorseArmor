"""Build CraftHorseArmor ZIPs for the supported Minecraft Java data pack formats."""

import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DESCRIPTION = "CraftHorseArmor by myzticdev - Craft iron, golden, diamond, and copper horse armor."
BUNDLE = "CraftHorseArmor-myzticdev-All-Versions.zip"
STABLE_MAX_FORMAT = 129
COPPER_MIN_FORMAT = 88
MATERIALS = {
    "iron": "iron_ingot",
    "golden": "gold_ingot",
    "diamond": "diamond",
}
OVERLAYS = (
    ("overlay_1_20_5", 41, 47, "stack"),
    ("overlay_1_21", 48, 56, "stack"),
    ("overlay_1_21_2", 57, COPPER_MIN_FORMAT - 1, "strings"),
    ("overlay_1_21_9", COPPER_MIN_FORMAT, STABLE_MAX_FORMAT, "strings"),
)


def json_bytes(value):
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def recipe_files(pack_format, schema):
    directory = "recipe" if pack_format >= 48 else "recipes"
    materials = dict(MATERIALS)
    if pack_format >= COPPER_MIN_FORMAT:
        materials["copper"] = "copper_ingot"

    files = {}
    for armor, material in materials.items():
        item = f"minecraft:{material}"
        result = f"{armor}_horse_armor"
        files[f"data/crafthorsearmor/{directory}/{result}.json"] = json_bytes({
            "type": "crafting_shaped" if schema == "plain" else "minecraft:crafting_shaped",
            "pattern": ["X X", "XXX", "X X"],
            "key": {"X": item if schema == "strings" else {"item": item}},
            "result": {
                ("id" if schema in {"stack", "strings"} else "item"): f"minecraft:{result}",
                "count": 1,
            },
        })
    return files


def pack_files(target):
    pack_format = target["pack_format"]
    schema = target["schema"]
    metadata = {"pack": {"description": DESCRIPTION}}
    pack = metadata["pack"]
    files = {}

    if schema == "snapshot":
        # 26.4 snapshots 1–10 used formats 122.0 through 128.0.
        pack.update(min_format=[122, 0], max_format=[128, 0])
        schema = "strings"
    else:
        pack["pack_format"] = pack_format

    if schema == "modern":
        # Keep legacy metadata through 1.21.8 and the newer format fields for 1.21.9+.
        pack.update(
            supported_formats={"min_inclusive": 18, "max_inclusive": 81},
            min_format=[18, 0],
            max_format=[STABLE_MAX_FORMAT, 0],
        )
        entries = []
        for directory, low, high, overlay_schema in OVERLAYS:
            entries.append({
                "directory": directory,
                "formats": {"min_inclusive": low, "max_inclusive": high},
                "min_format": [low, 0],
                "max_format": [high, 0 if high == STABLE_MAX_FORMAT else 2147483647],
            })
            files.update({
                f"{directory}/{path}": content
                for path, content in recipe_files(low, overlay_schema).items()
            })
        metadata["overlays"] = {"entries": entries}
        schema = "legacy"

    files["pack.mcmeta"] = json_bytes(metadata)
    files.update(recipe_files(pack_format, schema))
    return files


def archive(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as bundle:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, content)
    return output.getvalue()


def release_files():
    source = ROOT / "src"
    targets = json.loads((source / "targets.json").read_text(encoding="utf-8"))
    files = {
        f"CraftHorseArmor-{target['range']}.zip": archive(pack_files(target))
        for target in targets
    }
    files["SHA256SUMS.txt"] = "".join(
        f"{hashlib.sha256(content).hexdigest()}  {name}\n"
        for name, content in sorted(files.items())
    ).encode("ascii")
    files[BUNDLE] = archive(files)
    return files


if __name__ == "__main__":
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    files = release_files()
    for name, data in files.items():
        (dist / name).write_bytes(data)
    print(f"Built {len(files) - 2} datapack ZIPs, the all-versions bundle, and SHA256SUMS.txt.")
