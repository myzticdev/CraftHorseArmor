"""Check recipe compatibility and the downloadable ZIPs."""

import hashlib
import io
import json
import unittest
import zipfile

import build


def unpack(content):
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        if archive.testzip() is not None:
            raise AssertionError("Corrupt ZIP")
        return {name: archive.read(name) for name in archive.namelist()}


class TestBuild(unittest.TestCase):
    def check_recipes(self, files, pack_format, copper=False, plain=False):
        folder = "recipes" if pack_format < 48 else "recipe"
        materials = {"iron": "iron_ingot", "golden": "gold_ingot", "diamond": "diamond"}
        if copper:
            materials["copper"] = "copper_ingot"
        expected = {}
        for armor, material in materials.items():
            result = f"{armor}_horse_armor"
            ingredient = f"minecraft:{material}"
            expected[f"data/crafthorsearmor/{folder}/{result}.json"] = {
                "type": "crafting_shaped" if plain else "minecraft:crafting_shaped",
                "pattern": ["X X", "XXX", "X X"],
                "key": {"X": {"item": ingredient} if pack_format < 57 else ingredient},
                "result": {"item" if pack_format < 41 else "id": f"minecraft:{result}", "count": 1},
            }
        self.assertEqual(
            {path: json.loads(data) for path, data in files.items() if f"/{folder}/" in path},
            expected,
        )

    def test_legacy_packs(self):
        versions = {
            "1.13-1.13.2": 4,
            "1.14-1.14.4": 4,
            "1.15-1.16.1": 5,
            "1.16.2-1.16.5": 6,
            "1.17-1.17.1": 7,
            "1.18-1.18.1": 8,
            "1.18.2": 9,
            "1.19-1.19.3": 10,
            "1.19.4": 12,
            "1.20-1.20.1": 15,
        }
        release = build.release_files()
        for version, pack_format in versions.items():
            with self.subTest(version=version):
                files = unpack(release[f"CraftHorseArmor-{version}.zip"])
                self.assertEqual(json.loads(files["pack.mcmeta"])["pack"]["pack_format"], pack_format)
                self.assertEqual(len(files), 4)
                self.check_recipes(files, pack_format, plain=version == "1.13-1.13.2")

    def test_modern_overlays(self):
        files = unpack(build.release_files()["CraftHorseArmor-1.20.2-26.4.zip"])
        metadata = json.loads(files["pack.mcmeta"])
        self.assertEqual(metadata["pack"]["pack_format"], 18)
        self.assertEqual(metadata["pack"]["supported_formats"], {"min_inclusive": 18, "max_inclusive": 81})
        self.assertEqual(metadata["pack"]["min_format"], [18, 0])
        self.assertEqual(metadata["pack"]["max_format"], [129, 0])
        for pack_format in range(18, 130):
            with self.subTest(pack_format=pack_format):
                active = {path: data for path, data in files.items() if path.startswith("data/")}
                matching = []
                for entry in metadata["overlays"]["entries"]:
                    formats = entry["formats"]
                    low, high = formats["min_inclusive"], formats["max_inclusive"]
                    self.assertEqual(entry["min_format"], [low, 0])
                    self.assertEqual(entry["max_format"], [high, 0 if high == 129 else 2147483647])
                    if low <= pack_format <= high:
                        matching.append(entry)
                        prefix = entry["directory"] + "/"
                        active.update({path.removeprefix(prefix): data for path, data in files.items()
                                       if path.startswith(prefix)})
                self.assertEqual(len(matching), int(pack_format >= 41))
                self.check_recipes(active, pack_format, copper=pack_format >= 88)

    def test_snapshot_pack(self):
        files = unpack(build.release_files()["CraftHorseArmor-26.4-snapshot-1-10.zip"])
        metadata = json.loads(files["pack.mcmeta"])["pack"]
        self.assertEqual(metadata["min_format"], [122, 0])
        self.assertEqual(metadata["max_format"], [128, 0])
        self.assertNotIn("pack_format", metadata)
        self.check_recipes(files, 122, copper=True)

    def test_bundle_checksums_and_reproducibility(self):
        files = build.release_files()
        packs = {name: data for name, data in files.items() if name != build.BUNDLE}
        self.assertEqual(len(packs), 13)
        self.assertEqual(unpack(files[build.BUNDLE]), packs)
        expected = [f"{hashlib.sha256(data).hexdigest()}  {name}"
                    for name, data in sorted(packs.items()) if name.endswith(".zip")]
        self.assertEqual(packs["SHA256SUMS.txt"].decode("ascii").splitlines(), expected)
        self.assertEqual(files, build.release_files())
