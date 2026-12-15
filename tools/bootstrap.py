"""Preview, install or verify studio files in an existing game."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ".agents/skills/validate-mz-project/"
VALIDATOR = SKILL + "scripts/validate.py"
MANIFEST = ".studio/manifest.json"
PACKAGE = {
    dest: "distribution/" + dest for dest in (
        ".codex/config.toml", "studio/mcp/package.json", "studio/mcp/package-lock.json",
        "studio/mcp/launch.py", "studio/mcp/map_guard.py", "studio/mcp/README.md", "studio/mcp/.gitignore",
        "AGENTS.md", ".agents/skills/discover-resources/SKILL.md", SKILL + "SKILL.md", VALIDATOR,
        'studio/asset-studio/index.html',
        'studio/asset-studio/app.js',
        'studio/asset-studio/app.css',
        'studio/asset-studio/server.py',
        'studio/asset-studio/studio.py',
        'studio/asset-studio/requirements.txt',
        'studio/asset-studio/README.md',
        "studio/docs/starting-a-project.md", "studio/templates/project-brief.md",
    )
}
for profile in ("qa-engineer", "rpg-maker-engineer"):
    dest = f".codex/agents/{profile}.toml"
    PACKAGE[dest] = dest


MZ = "rpg-maker-mz"
GODOT = "godot"
GSKILL = ".agents/skills/validate-godot-project/"
GVALIDATOR = GSKILL + "scripts/validate.py"
SHARED = {k: v for k, v in PACKAGE.items() if k in (
    ".codex/agents/qa-engineer.toml", ".agents/skills/discover-resources/SKILL.md"
) or k.startswith("studio/asset-studio/") and not k.endswith(("README.md", "index.html"))}
GODOT_PACKAGE = {**SHARED, **{dest: "distribution/godot/" + dest for dest in (
    "AGENTS.md", ".codex/config.toml", GSKILL + "SKILL.md", GVALIDATOR,
    "studio/mcp/launch.py", "studio/mcp/README.md", "studio/docs/starting-a-project.md",
    "studio/asset-studio/index.html", "studio/asset-studio/README.md", "studio/.gdignore",
    "studio/templates/project-brief.md",
)}}
GODOT_PACKAGE[".codex/agents/godot-engineer.toml"] = ".codex/agents/godot-engineer.toml"
PACKAGES = {MZ: PACKAGE, GODOT: GODOT_PACKAGE}


def require_engine(root, engine):
    # Reject known opposite-engine entry points without touching user files.
    other = GODOT if engine == MZ else MZ
    for name in sorted(PACKAGES[other].keys() - PACKAGES[engine].keys()):
        if name.startswith((".codex/agents/", ".agents/skills/")) and destination(root, name).exists():
            raise ValueError(f"{name}: conflicting {other} component; use a clean target")
    for name, marker in ((MZ, "game.rmmzproject"), (GODOT, "project.godot")):
        path = destination(root, marker)
        if name != engine and path.exists():
            raise ValueError(f"{marker}: conflicting engine")
        if name == engine and not path.is_file():
            raise ValueError(f"{marker}: missing project")


def full_id(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", value)


def package_at(revision, engine):
    if not full_id(revision):
        raise ValueError("revision must be a full Git commit ID")

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args],
                                       cwd=ROOT, stderr=subprocess.PIPE)

    try:
        if git("cat-file", "-t", revision).strip() != b"commit":
            raise ValueError("revision must identify a commit")
        files = {}
        for dest, source in PACKAGES[engine].items():
            entry = git("ls-tree", revision, "--", source)
            if not entry.startswith((b"100644 blob ", b"100755 blob ")):
                raise ValueError(f"incomplete revision: {source}")
            files[dest] = git("cat-file", "blob", revision + ":" + source)
        return files
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"unavailable revision: {revision}") from exc


def destination(root, name):
    path = root
    for part in Path(name).parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"{name}: symbolic link at {path.relative_to(root)}")
        if path != root / name and path.exists() and not path.is_dir():
            raise ValueError(f"{name}: blocked parent {path.relative_to(root)}")
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(root):
    path = destination(root, MANIFEST)
    if not path.is_file():
        raise ValueError(f"{MANIFEST}: missing or invalid file")
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        hashes = record["files"]
        engine = record.get("engine", MZ)
        if (not full_id(record["revision"]) or not isinstance(hashes, dict)
                or hashes.keys() != PACKAGES[engine].keys()
                or not all(isinstance(h, str) and re.fullmatch("[a-f0-9]{64}", h)
                           for h in hashes.values())):
            raise ValueError
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"{MANIFEST}: invalid manifest") from exc
    require_engine(root, engine)
    issues = []
    for name, expected in hashes.items():
        try:
            target = destination(root, name)
            if not target.is_file():
                issues.append(f"{name}: missing or invalid file")
            elif digest(target.read_bytes()) != expected:
                issues.append(f"{name}: modified")
        except (ValueError, OSError) as exc:
            issues.append(str(exc))
    if issues:
        raise ValueError("\n".join(issues))
    print("All managed files match", record["revision"])


def prepare(root, revision, install, engine):
    require_engine(root, engine)
    files = package_at(revision, engine)
    record = {"revision": revision, "files": {p: digest(b) for p, b in files.items()}}
    if engine != MZ:
        record["engine"] = engine
    files[MANIFEST] = (json.dumps(record, indent=2) + "\n").encode()
    print(revision, *files, sep="\n")
    # Execute only a trusted revision. -I isolates imports, not filesystem access.
    with tempfile.TemporaryDirectory() as tmp:
        validator = Path(tmp) / "validate.py"
        validator.write_bytes(files[GVALIDATOR if engine == GODOT else VALIDATOR])
        result = subprocess.run([sys.executable, "-IB", str(validator), str(root.resolve())],
                                cwd=tmp, capture_output=True, text=True)
        if result.returncode:
            raise ValueError(result.stderr.strip() or "project validation failed")
    conflicts = []
    for name in files:
        try:
            if destination(root, name).exists():
                conflicts.append(f"{name}: already exists")
        except ValueError as exc:
            conflicts.append(str(exc))
    if conflicts:
        raise ValueError("\n".join(conflicts))
    if not install:
        return
    created = []
    try:
        for name, data in files.items():
            target = destination(root, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                created.append(name)
                stream.write(data)
    except OSError:
        print("Files created before interruption:", *created, file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="operation")
    for op in ("preview", "install", "check"):
        sub = commands.add_parser(op)
        sub.add_argument("project", type=Path)
        if op != "check":
            sub.add_argument("--engine", choices=PACKAGES, default=MZ)
            sub.add_argument("--revision", required=True)
    args = parser.parse_args()
    if args.project.is_symlink() or not args.project.is_dir():
        parser.error("Expected an existing project directory")
    if args.operation == "check":
        check(args.project)
    else:
        prepare(args.project, args.revision, args.operation == "install", args.engine)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
