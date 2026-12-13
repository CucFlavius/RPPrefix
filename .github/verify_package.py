"""Guard deliberate releases and verify that the packager produced an installable ZIP."""
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_FILES = {"Button.lua", "RPPrefix.lua", "RPPrefix.toc", "LICENSE"}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def gate():
    ref = os.environ.get("GITHUB_REF", "")
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or not ref.startswith("refs/tags/"):
        return
    version = re.fullmatch(r"refs/tags/v([0-9]+\.[0-9]+)", ref)
    require(version, "Release tag must be exactly vMAJOR.MINOR (for example v1.07).")
    toc = (ROOT / "RPPrefix.toc").read_text(encoding="utf-8-sig")
    require(re.findall(r"^## Version:\s*(\S+)\s*$", toc, re.M) == [version[1]],
            "Release tag does not match the TOC version.")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    require(changelog.splitlines()[0] == "# " + version[1],
            "Update CHANGELOG.md to start with the tagged version.")
    require(subprocess.run(
        ["git", "merge-base", "--is-ancestor", "HEAD", "refs/remotes/origin/main"],
        cwd=ROOT, check=False,
    ).returncode == 0, "Release commit must already be on origin/main.")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        output.write("release=true\n")


def verify_zip(directory):
    archives = sorted(directory.glob("*.zip"))
    require(len(archives) == 1, f"Expected exactly one ZIP, found {archives}.")
    with zipfile.ZipFile(archives[0]) as archive:
        require(archive.testzip() is None, "ZIP CRC check failed.")
        entries = [info.filename for info in archive.infolist() if not info.is_dir()]
        expected = {"RPPrefix/" + name for name in PACKAGE_FILES}
        require(len(entries) == len(expected) and set(entries) == expected,
                f"Unexpected ZIP contents: {entries}")
        require(all(not info.is_dir() or info.filename == "RPPrefix/"
                    for info in archive.infolist()), "Unexpected ZIP directory.")
        for name in PACKAGE_FILES:
            source = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            packed = archive.read("RPPrefix/" + name).replace(b"\r\n", b"\n")
            require(source == packed, f"Packaged {name} differs from source.")
        toc = archive.read("RPPrefix/RPPrefix.toc").decode("utf-8-sig")
        scripts = [line.strip() for line in toc.splitlines()
                   if line.strip() and not line.startswith("#")]
        require(scripts == ["Button.lua", "RPPrefix.lua"], "Invalid TOC file/load order.")
    print(f"Verified package: {archives[0]}")


if __name__ == "__main__":
    if sys.argv[1:] == ["gate"]:
        gate()
    elif len(sys.argv) == 3 and sys.argv[1] == "zip":
        verify_zip(Path(sys.argv[2]))
    else:
        raise SystemExit("usage: verify_package.py gate | zip DIRECTORY")