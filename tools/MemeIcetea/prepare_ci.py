"""Bootstrap an empty Windows CI checkout without reading local player files."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile

PYTHON_URL = "https://www.python.org/ftp/python/3.14.5/python-3.14.5-embed-amd64.zip"
PYTHON_HASH = "ba6bd811c4eedb19195cf275770ef127e893d63701e24152606e2cb76f6d876a"
REPO = "WeskNissenFOX/petitplanet-resource-map"


def verified_download(path, url, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        subprocess.run(["curl.exe", "--fail", "--location", "--silent", "--show-error",
                        "--proto", "=https", "--retry", "3", "--max-time", "300",
                        "--output", str(path), url], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected.lower():
        raise ValueError(f"SHA256 mismatch for {path}")


def prepare():
    version = json.loads(Path("update.json").read_text(encoding="utf-8-sig"))["version"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:\.\d+)?", version):
        raise ValueError("Unexpected version")
    if os.getenv("GITHUB_REF_TYPE") == "tag" and os.getenv("GITHUB_REF_NAME") != version + "-MemeIcetea":
        raise ValueError("Git tag must match the version being packaged")
    if Path("runtime").exists() or Path("map-assets").exists():
        raise FileExistsError("CI preparation requires a clean checkout")
    notes = Path(f"GITHUB_RELEASE_{version}.md").read_text(encoding="utf-8-sig")
    expected = re.search(r"完整包 SHA256[：:]\s*[^0-9a-fA-F]*([0-9a-fA-F]{64})", notes)
    if not expected:
        raise ValueError("Cannot locate the Windows release digest")
    cache = Path("_build/upstream")
    release = cache / f"{version}.zip"
    embed = cache / "python.zip"
    url = f"https://github.com/{REPO}/releases/download/{version}/PetitPlanet-Resource-Map-{version}-windows-x64.zip"
    verified_download(release, url, expected[1])
    verified_download(embed, PYTHON_URL, PYTHON_HASH)
    with zipfile.ZipFile(embed) as src:
        src.extractall("runtime")
    Path("runtime/python314._pth").write_text(
        "python314.zip\n.\n..\nLib\\site-packages\nimport site\n", encoding="ascii")
    with zipfile.ZipFile(release) as src:
        for name in src.namelist():
            if name.startswith("runtime/Lib/site-packages/") or name == "map-assets/vendor/three.min.js":
                src.extract(name)
    subprocess.run([str(Path("runtime/python.exe").resolve()), "-c",
                    "import numpy, PIL; print(numpy.__version__, PIL.__version__)"], check=True)


if __name__ == "__main__":
    prepare()
