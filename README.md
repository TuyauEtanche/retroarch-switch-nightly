# RetroArch nightlies for Switch, as a .zip

Unofficial repackaging of the official [RetroArch Switch nightlies](https://buildbot.libretro.com/nightly/nintendo/switch/libnx/), so they can be installed from Sphaira's GitHub menu. The official builds are only published as a large `.7z`, which Sphaira can't install. Not affiliated with libretro.

Every Monday, a GitHub Action takes the newest nightly and publishes a release if there is a new one. The files are not modified. A nightly is skipped if a file is missing or was built with the old ABI, which causes Sphaira's ABI warning on firmware 21 and later. The five newest releases are kept, so you can go back if a nightly is broken.

## Contents

| File | Installed to |
|---|---|
| RetroArch | `/switch/Retroarch/retroarch_switch.nro` |
| Gambatte, melonDS, mGBA, Mupen64Plus-Next, Nestopia, Snes9x | `/retroarch/cores/` |

This is an update for an existing RetroArch setup: assets, core info files and other cores are not included. Settings and saves are not touched. Save states may not load after a core update.

## Install

In Sphaira, open the GitHub menu, add `https://github.com/TuyauEtanche/retroarch-switch-nightly`, then select it and pick a release. Close RetroArch first.

## Source code and licenses

The binaries are built by libretro and keep their own licenses. Some cores, such as Snes9x, do not allow commercial use.

- [RetroArch](https://github.com/libretro/RetroArch)
- [Gambatte](https://github.com/libretro/gambatte-libretro)
- [melonDS](https://github.com/libretro/melonDS)
- [mGBA](https://github.com/libretro/mgba)
- [Mupen64Plus-Next](https://github.com/libretro/mupen64plus-libretro-nx)
- [Nestopia](https://github.com/libretro/nestopia)
- [Snes9x](https://github.com/libretro/snes9x)
