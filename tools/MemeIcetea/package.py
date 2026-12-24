"""Package local sources with verified release data and the portable runtime."""
import hashlib
from pathlib import Path
import re
import sys
import zipfile

# No account data from the working state directory may enter an archive.
STATIC = {"state/" + name + ".json" for name in (
    "codex_catalog", "quality_by_config", "quality_by_name", "recipe_catalog", "terrain_names"
)}


def package(version, release):
    label = version + "-MemeIcetea"
    out = Path("dist", label)
    exe = out / "PetitPlanet Map.exe"
    archive = out / f"PetitPlanet Map {label}.zip"
    notes = Path(f"GITHUB_RELEASE_{version}.md")
    hashes = re.findall(r"\b[0-9a-fA-F]{64}\b", notes.read_text(encoding="utf-8-sig"))
    digest = hashlib.sha256(release.read_bytes()).hexdigest()
    if digest not in {v.lower() for v in hashes}:
        raise ValueError(f"Unexpected SHA256 for {release}: {digest}")
    if label not in Path("使用说明.txt").read_text(encoding="utf-8-sig").splitlines()[0]:
        raise ValueError(f"Update 使用说明.txt for {label}")
    if f'const APP_VERSION="{version}"' not in Path("snapshot_view.html").read_text(encoding="utf-8-sig"):
        raise ValueError("Map and launcher versions differ")
    files = ["snapshot_view.html", "使用说明.txt", "水波纹动效对比.html", "requirements.txt",
             "LICENSE", "THIRD_PARTY_NOTICES.md", "README.md", "MEMEICETEA.md"]
    icons = sorted(Path("icons").glob("*.png"))
    if not icons:
        raise ValueError("Missing local icon library")
    temp = archive.with_suffix(".partial")
    with zipfile.ZipFile(release) as src, zipfile.ZipFile(
        temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as dst:
        # The release supplies a manifest of top-level Python modules. Use our
        # merged versions of these files, never the downloaded executable.
        for name in src.namelist():
            if "/" not in name and name.endswith(".py"):
                dst.write(name)
            elif name.startswith(("map-assets/", "docs/screenshots/")) or name in STATIC:
                dst.writestr(name, src.read(name))
        for name in files:
            dst.write(name)
        dst.write(notes, "RELEASE_NOTES.md")
        dst.write(exe, exe.name)
        dst.write("icons/manifest.json")
        for icon in icons:
            dst.write(icon)
        for file in sorted(Path("runtime").rglob("*")):
            if file.is_file() and "__pycache__" not in file.parts and file.suffix not in (".log", ".pyc"):
                dst.write(file)
    with zipfile.ZipFile(temp) as z:
        names = set(z.namelist())
        required = {"runtime/python.exe", "snapshot_server.py", "map-assets/road-palette.js",
                    "map-assets/vendor/three.min.js", "icons/manifest.json", exe.name}
        if len(names) != len(z.namelist()) or not required <= names:
            raise ValueError(f"Duplicate or missing files: {required - names}")
        if {f for f in names if f.startswith("state/")} != STATIC:
            raise ValueError("Unexpected state files")
        if z.testzip() or z.read(exe.name) != exe.read_bytes():
            raise ValueError("ZIP verification failed")
    temp.replace(archive)
    print(f"{archive} ({len(names)} files, {len(icons)} icons)")
    print("SHA256", hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__ == "__main__":
    package(sys.argv[1], Path(sys.argv[2]))
