"""Start the pinned local MCP server from the game root on macOS."""
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = HERE / "node_modules/rpgmaker-mz-mcp"


def command(engineer):
    if Path.cwd() != ROOT or not (ROOT / "game.rmmzproject").is_file():
        sys.exit("Wrong project. Start Codex from the installed game root.")
    if (ROOT / "data").is_symlink() or not (ROOT / "data/System.json").is_file():
        sys.exit("Invalid project data directory")
    if os.environ.get("RPGMAKER_PROJECT_PATH") and Path(
            os.environ["RPGMAKER_PROJECT_PATH"]).resolve() != ROOT:
        sys.exit("Wrong project in RPGMAKER_PROJECT_PATH")
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        sys.exit("This integration requires macOS sandbox-exec")
    if not (PACKAGE / "dist/index.js").is_file():
        sys.exit("Run npm ci --ignore-scripts in studio/mcp first")
    version = json.loads((PACKAGE / "package.json").read_text())["version"]
    if version != "1.4.0":
        sys.exit("Unexpected MCP version")
    server = ["node", str(PACKAGE / "dist/index.js")]
    if engineer:
        return server
    policy = '(version 1)(allow default)(deny file-write* (subpath (param "GAME")))'
    return ["/usr/bin/sandbox-exec", "-D", f"GAME={ROOT}", "-p", policy, *server]


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--engineer"]):
        sys.exit("Expected no arguments or --engineer")
    args = command(bool(sys.argv[1:]))
    os.environ["RPGMAKER_PROJECT_PATH"] = str(ROOT)
    os.execvp(args[0], args)
