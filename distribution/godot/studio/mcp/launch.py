"""Opt-in macOS launcher, only for a designated disposable copy."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile

PIN = "ff65bf18f128dbf471336b9710b9ddfe468ca7ce"
ROOT = Path(__file__).resolve().parents[2]


def main():
    if Path.cwd() != ROOT or str(ROOT) != os.getenv("STUDIO_PLAYGROUND"):
        sys.exit("Wrong project: explicitly designate the disposable copy")
    if not (ROOT / "project.godot").is_file() or any(p.is_symlink() for p in ROOT.rglob("*")):
        sys.exit("Missing project or linked paths")
    sandbox = "/usr/bin/sandbox-exec"
    if sys.platform != "darwin" or not Path(sandbox).is_file():
        sys.exit("macOS isolation required")
    binary = Path(os.environ["STUDIO_MCP_BIN"]).resolve(strict=True)
    godot = Path(os.environ["GODOT_PATH"]).resolve(strict=True)
    if ROOT in binary.parents or ROOT in godot.parents or not godot.is_file():
        sys.exit("Use external executables")
    if hashlib.sha256(binary.read_bytes()).hexdigest() != os.environ["STUDIO_MCP_SHA256"]:
        sys.exit("Verify binary built from " + PIN)
    runtime = Path(tempfile.mkdtemp(prefix="studio-godot-")).resolve()
    policy = """(version 1)(allow default)(deny file-write*)
    (allow file-write* (subpath (param "GAME")) (subpath (param "RUNTIME")) (literal "/dev/null"))"""
    env = {"HOME": str(runtime), "TMPDIR": str(runtime), "PATH": "/usr/bin:/bin"}
    os.execve(sandbox, [sandbox, "-D", f"GAME={ROOT}", "-D", f"RUNTIME={runtime}",
                        "-p", policy, str(binary), "--project", str(ROOT),
                        "--godot", str(godot), "--tools", "project,game"], env)


if __name__ == "__main__":
    main()
