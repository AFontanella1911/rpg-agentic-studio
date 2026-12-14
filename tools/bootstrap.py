"""Preview, install, update or verify studio files in an existing game."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
import re
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ".agents/skills/validate-mz-project/"
VALIDATOR = SKILL + "scripts/validate.py"
MANIFEST = ".studio/manifest.json"
PLUGIN_CHECKS = ".agents/skills/discover-resources/scripts/plugin_checks.py"
ENGINEERING = (".agents/skills/game-engineering/SKILL.md", "studio/templates/architecture.md")
PACKAGE = {
    dest: "distribution/" + dest for dest in (
        *ENGINEERING, PLUGIN_CHECKS, "studio/mcp/check_exit.py", "studio/mcp/gated-exit.md",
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


def full_id(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", value)


LAYOUT_008 = frozenset(PACKAGE).difference(ENGINEERING)
LAYOUT_007 = LAYOUT_008 - {PLUGIN_CHECKS}
LAYOUT_006 = LAYOUT_007 - {"studio/mcp/check_exit.py", "studio/mcp/gated-exit.md"}
LAYOUT_005 = frozenset(p for p in LAYOUT_006 if not p.startswith("studio/asset-studio/"))
LAYOUTS = (LAYOUT_005, LAYOUT_006, LAYOUT_007, LAYOUT_008, frozenset(PACKAGE))


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args],
                                   cwd=ROOT, stderr=subprocess.PIPE)


def package_at(revision, historical=False):
    if not full_id(revision):
        raise ValueError("revision must be a full Git commit ID")
    try:
        if git("cat-file", "-t", revision).strip() != b"commit":
            raise ValueError("revision must identify a commit")
        entries = {}
        for row in git("ls-tree", "-z", revision, "--", *PACKAGE.values()).split(b"\0"):
            if row:
                meta, path = row.split(b"\t", 1)
                entries[path.decode()] = meta
        layout = PACKAGE.keys()
        if historical:
            layout = {p for p, source in PACKAGE.items() if source in entries}
            if layout not in LAYOUTS:
                raise ValueError("unsupported historical package layout")
        files = {}
        for dest, source in PACKAGE.items():
            if dest not in layout:
                continue
            entry = entries.get(source, b"")
            if not entry.startswith((b"100644 blob ", b"100755 blob ")):
                raise ValueError(f"incomplete revision: {source}")
            files[dest] = git("cat-file", "blob", entry.split()[2].decode())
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


def verified_record(root):
    path = destination(root, MANIFEST)
    if not path.is_file():
        raise ValueError(f"{MANIFEST}: missing or invalid file")
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        hashes = record["files"]
        if (not full_id(record["revision"]) or not isinstance(hashes, dict)
                or hashes.keys() not in LAYOUTS
                or not all(isinstance(h, str) and re.fullmatch("[a-f0-9]{64}", h)
                           for h in hashes.values())):
            raise ValueError
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"{MANIFEST}: invalid manifest") from exc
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
    return record


def check(root):
    print("All managed files match", verified_record(root)["revision"])


def manifest_bytes(revision, files):
    record = {"revision": revision, "files": {p: digest(b) for p, b in files.items()}}
    return (json.dumps(record, indent=2) + "\n").encode()


def write_update(root, name, data, adding):
    target = destination(root, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    if adding:
        with target.open("xb") as stream:
            stream.write(data)
        return
    # Replace the directory entry so even a hard-linked backup remains intact.
    temp = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
    try:
        with temp:
            temp.write(data)
        os.replace(temp.name, target)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def update(root, revision, apply):
    record = verified_record(root)
    baseline = record["revision"]
    print("From", baseline, "to", revision)
    runpy.run_path(str(ROOT / PACKAGE[VALIDATOR]))["validate"](root)
    old = package_at(baseline, historical=True)
    if old.keys() != record["files"].keys():
        raise ValueError(f"{MANIFEST}: layout differs from installed revision")
    for name, data in old.items():
        if digest(data) != record["files"][name]:
            raise ValueError(f"{name}: manifest differs from installed revision")
    files = package_at(revision)
    try:
        git("merge-base", "--is-ancestor", baseline, revision)
    except subprocess.CalledProcessError as exc:
        raise ValueError("target must be the same revision or a verified descendant") from exc

    changes = {}
    conflicts = []
    for name, data in files.items():
        if name not in old:
            action = "add"
            try:
                if destination(root, name).exists():
                    conflicts.append(f"{name}: already exists")
            except ValueError as exc:
                conflicts.append(str(exc))
        else:
            action = "unchanged" if old[name] == data else "change"
        print(action, name)
        if action != "unchanged":
            changes[name] = data
    if baseline != revision:
        changes[MANIFEST] = manifest_bytes(revision, files)
    print("change" if MANIFEST in changes else "unchanged", MANIFEST)
    if conflicts:
        raise ValueError("\n".join(conflicts))
    if not apply:
        return
    completed = []
    for name, data in changes.items():
        try:
            write_update(root, name, data, name != MANIFEST and name not in old)
        except (OSError, ValueError) as exc:
            done = ", ".join(completed) or "none"
            raise ValueError(f"Completed: {done}\nFailed: {name}: {exc}\n"
                             "Restore the project from backup before retrying.") from exc
        completed.append(name)


def prepare(root, revision, install):
    files = package_at(revision)
    files[MANIFEST] = manifest_bytes(revision, files)
    print(revision, *files, sep="\n")
    runpy.run_path(str(ROOT / PACKAGE[VALIDATOR]))["validate"](root)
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
    for op in ("preview", "install", "check", "preview-update", "update"):
        sub = commands.add_parser(op)
        sub.add_argument("project", type=Path)
        if op != "check":
            sub.add_argument("--revision", required=True)
    args = parser.parse_args()
    if args.project.is_symlink() or not args.project.is_dir():
        parser.error("Expected an existing project directory")
    if args.operation == "check":
        check(args.project)
    elif args.operation in ("preview-update", "update"):
        update(args.project, args.revision, args.operation == "update")
    else:
        prepare(args.project, args.revision, args.operation == "install")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
