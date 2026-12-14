"""Read-only checks for an explicitly reviewed MZ plugin trial."""
import hashlib
from pathlib import Path


def check_order(entries, plugin, required_before):
    """Use registry order and only prerequisites documented to load first."""
    positions = {}
    for index, entry in enumerate(entries):
        name = entry["name"]
        if name in positions:
            raise ValueError(f"{name}: duplicate registry entry")
        positions[name] = index
    for name in [plugin, *required_before]:
        if name not in positions:
            raise ValueError(f"{name}: missing")
        if entries[positions[name]]["status"] is not True:
            raise ValueError(f"{name}: disabled")
        if name != plugin and positions[name] >= positions[plugin]:
            raise ValueError(f"{name}: late, must precede {plugin}")


def check_hashes(expected):
    """Check the entire caller-supplied path to SHA-256 mapping before any write."""
    if not expected:
        raise ValueError("Missing baseline")
    for name, digest in expected.items():
        path = Path(name)
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"{path}: expected a regular file")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{path}: changed, preserve local edits and stop")
