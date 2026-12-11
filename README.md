# CraftHorseArmor

Craft iron, golden, diamond, and copper horse armor in Minecraft Java Edition. Each recipe uses seven matching materials to make one piece of horse armor. This vanilla datapack by [myzticdev](https://mc.myztic.dev/) requires no mods.

| | | |
| :---: | :---: | :---: |
| Material | | Material |
| Material | Material | Material |
| Material | | Material |

| Horse armor | Material | Minecraft Java |
| --- | --- | --- |
| Iron | Iron ingot | 1.13–26.4 |
| Golden | Gold ingot | 1.13–26.4 |
| Diamond | Diamond | 1.13–26.4 |
| Copper | Copper ingot | 1.21.9–26.4 |

Place the ingredients in a crafting table by hand. The new recipes do not automatically unlock in the recipe book. Leather horse armor uses the vanilla crafting recipe, and versions with netherite horse armor use the vanilla smithing upgrade from diamond horse armor.

## Downloads

Use [GitHub Releases](https://github.com/myzticdev/CraftHorseArmor/releases). Development builds are available from the latest successful [Build and validate workflow](https://github.com/myzticdev/CraftHorseArmor/actions/workflows/ci.yml).

| Minecraft Java | Datapack ZIP |
| --- | --- |
| 26.4 snapshots 1–10 | `CraftHorseArmor-26.4-snapshot-1-10.zip` (preview) |
| 1.20.2–26.4 | `CraftHorseArmor-1.20.2-26.4.zip` |
| 1.20–1.20.1 | `CraftHorseArmor-1.20-1.20.1.zip` |
| 1.19.4 | `CraftHorseArmor-1.19.4.zip` |
| 1.19–1.19.3 | `CraftHorseArmor-1.19-1.19.3.zip` |
| 1.18.2 | `CraftHorseArmor-1.18.2.zip` |
| 1.18–1.18.1 | `CraftHorseArmor-1.18-1.18.1.zip` |
| 1.17–1.17.1 | `CraftHorseArmor-1.17-1.17.1.zip` |
| 1.16.2–1.16.5 | `CraftHorseArmor-1.16.2-1.16.5.zip` |
| 1.15–1.16.1 | `CraftHorseArmor-1.15-1.16.1.zip` |
| 1.14–1.14.4 | `CraftHorseArmor-1.14-1.14.4.zip` |
| 1.13–1.13.2 | `CraftHorseArmor-1.13-1.13.2.zip` |

## Install

1. Select the ZIP for your Minecraft Java version. If you downloaded the All-Versions bundle, extract it first and select one inner ZIP.
2. Put that ZIP in your world's `datapacks/` folder. For multiplayer, install it on the server.
3. Reopen the world or run `/reload`, then confirm the pack appears in `/datapack list enabled`.

## Build

Use Python 3.11 or later.

```sh
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/build.py
```

The build writes 12 installable ZIPs, an All-Versions bundle, and SHA-256 checksums to `dist/`. Tests check recipe contents, overlay selection across the modern format range, and repeatable archives.
