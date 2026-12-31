"""Repackage an official RetroArch Switch nightly (.7z) as a small .zip for Sphaira."""
import argparse, hashlib, re, shutil, struct, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path

BASE = "https://buildbot.libretro.com/nightly/nintendo/switch/libnx/"
CORES = ["gambatte", "melonds", "mgba", "mupen64plus_next", "nestopia", "snes9x"]
# path inside the official archive -> path on the SD card
FILES = {"switch/retroarch_switch.nro": "switch/Retroarch/retroarch_switch.nro"}
FILES.update({f"retroarch/cores/{c}_libretro_libnx.nro": f"retroarch/cores/{c}_libretro_libnx.nro" for c in CORES})
MAX_TRIES = 3  # a nightly can be broken or incomplete, so fall back to older ones


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "retroarch-repack"}), timeout=120)


def nightly_dates():
    with fetch(BASE) as r:
        page = r.read().decode("utf-8", "replace")
    return sorted(set(re.findall(r"(\d{4}-\d\d-\d\d)_RetroArch\.7z", page)), reverse=True)


def check_abi(path):
    """Require the LNY2 marker (ABI revision 1+) that libnx 4.10.0 and later adds after MOD0."""
    data = path.read_bytes()
    if data[0x10:0x14] != b"NRO0":
        raise ValueError(f"{path.name} is not an NRO")
    mod = struct.unpack_from("<I", data, 4)[0]
    if data[mod:mod + 4] != b"MOD0" or data[mod + 52:mod + 56] != b"LNY2" or struct.unpack_from("<I", data, mod + 56)[0] < 1:
        raise ValueError(f"{path.name} was built with the old ABI")


def repack(archive, date, out):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([shutil.which("7z") or "7z", "x", "-y", f"-o{tmp}", str(archive), *FILES], check=True, stdout=subprocess.DEVNULL)
        for src in FILES:
            if not (Path(tmp) / src).is_file():
                raise ValueError(f"{src} is missing from the nightly")
            check_abi(Path(tmp) / src)
        target = out / f"RetroArch-Switch-{date}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for src, dst in FILES.items():
                z.write(Path(tmp) / src, dst)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (out / "notes.md").write_text(
        f"Unmodified files from the official [{date} nightly]({BASE}{date}_RetroArch.7z).\n\n"
        f"Contents: RetroArch and these cores: {', '.join(CORES)}.\n\n"
        f"SHA-256: `{digest}`\n\nSource code and licenses: see the README.\n", encoding="utf-8")
    (out / "date.txt").write_text(date, encoding="utf-8")
    print(f"Created {target} ({target.stat().st_size} bytes)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("dist"))
    p.add_argument("--released", default="", help="date of the newest existing release")
    p.add_argument("--archive", type=Path, help="use a local .7z instead of downloading")
    p.add_argument("--date", help="date of the local .7z")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.archive:
        return repack(a.archive, a.date, a.out)

    dates = nightly_dates()
    if not dates:
        sys.exit("No nightlies found: the build server's page may have changed")
    newer = [d for d in dates if d > a.released]
    if not newer:
        return print(f"Nothing newer than {a.released}")
    for date in newer[:MAX_TRIES]:
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "RetroArch.7z"
            try:
                with fetch(f"{BASE}{date}_RetroArch.7z") as r, archive.open("wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
                return repack(archive, date, a.out)
            except (OSError, ValueError, subprocess.CalledProcessError) as e:
                print(f"Skipping {date}: {e}", file=sys.stderr)
    sys.exit("No usable nightly found")


if __name__ == "__main__":
    main()
