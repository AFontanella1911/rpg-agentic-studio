"""Static MZ input adapter. Read data as JSON without loading game scripts."""
from collections import defaultdict
import json
from pathlib import Path
import re


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def read(path):
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise ValueError(f"expected regular file: {path}")
    return path.read_text(encoding="utf-8-sig")


def load(path):
    try:
        return json.loads(read(path), object_pairs_hook=unique)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def address(kind, number):
    if type(number) is not int or number < 1:
        raise ValueError(f"invalid {kind} ID {number!r}")
    return f"{kind}:{number}"


def local(owner, letter):
    if not owner.startswith("map:") or letter not in ("A", "B", "C", "D"):
        raise ValueError(f"invalid self switch {owner} {letter}")
    return owner.replace("map:", "self:").replace("/event:", ":") + ":" + letter


def indexed(rows, label):
    if not isinstance(rows, list):
        raise ValueError(f"{label}: expected array")
    for index, row in enumerate(rows):
        if row is not None:
            if type(row["id"]) is not int or row["id"] != index or index == 0:
                raise ValueError(f"{label}: invalid ID at {index}")
            yield index, row


# Flow, presentation and literal commands with no variable or switch operands.
PLAIN = {0, 101, 102, 105, 108, 112, 113, 115, 118, 119, 124, 129,
         132, 133, 134, 135, 136, 137, 138, 139, 140, 204, 206, 211,
         212, 213, 214, 216, 217, 221, 222, 223, 224, 225, 230, 233,
         234, 235, 236, 241, 242, 243, 244, 245, 246, 249, 250, 251,
         261, 281, 282, 283, 284, 285, 302, 303, 351, 352, 353, 354,
         401, 402, 403, 404, 405, 408, 411, 412, 413, 601, 602, 603,
         604, 605, 657}


class Scan:
    def __init__(self):
        self.ids = {}
        self.references = defaultdict(list)
        self.calls = defaultdict(list)
        self.consumers = set()
        self.gaps = set()
        self.conflicts = set()

    def ref(self, kind, number, mode, owner, site):
        if kind == "self":
            if owner.startswith("common:"):
                self.gaps.add(f"{site}: caller-dependent self switch {number}")
                return
            key = local(owner, number)
        else:
            key = address(kind, number)
            if number > self.ids[kind]["limit"]:
                self.conflicts.add(f"{site}: {key} outside database")
        self.references[key].append(dict(owner=owner, mode=mode, site=site))

    def commands(self, commands, owner, location):
        for index, command in enumerate(commands):
            code, p = command["code"], command["parameters"]
            site = f"{location}/command:{index} ({code})"

            def read_id(kind, value):
                self.ref(kind, value, "read", owner, site)

            if code in (101, 102, 401, 405):
                strings = p[0] if code == 102 else p
                for text in strings:
                    if isinstance(text, str):
                        for number in re.findall(r"\\V\[(\d+)\]", text, re.I):
                            read_id("variable", int(number))
                        if re.search(r"\\V\[(?!\d+\])", text, re.I):
                            self.gaps.add(f"{site}: indirect text variable")
            if code in (121, 122):
                kind = "switch" if code == 121 else "variable"
                first, last = p[:2]
                address(kind, first)
                address(kind, last)
                if last < first or last > 9999:
                    raise ValueError(f"{site}: invalid range")
                for number in range(first, last + 1):
                    self.ref(kind, number, "write", owner, site)
                    if code == 122 and p[2]:
                        read_id(kind, number)
                if code == 122:
                    if p[3] == 1:
                        read_id("variable", p[4])
                    elif p[3] not in (0, 2, 3):
                        self.gaps.add(f"{site}: script or unknown variable operand")
            elif code == 111:
                if p[0] == 0:
                    read_id("switch", p[1])
                elif p[0] == 1:
                    read_id("variable", p[1])
                    if p[2] == 1:
                        read_id("variable", p[3])
                    elif p[2] != 0:
                        self.gaps.add(f"{site}: indirect comparison")
                elif p[0] == 2:
                    read_id("self", p[1])
                elif p[0] not in (3, 4, 5, 6, 7, 8, 9, 10, 11, 13):
                    self.gaps.add(f"{site}: script or unknown condition")
            elif code == 123:
                self.ref("self", p[0], "write", owner, site)
            elif code == 117:
                self.calls[owner].append((address("common", p[0]), site))
            elif code in (103, 104, 285):
                self.ref("variable", p[0], "write", owner, site)
                if code == 285 and p[2] == 1:
                    for number in p[3:5]:
                        read_id("variable", number)
            elif code in (201, 202, 203, 231, 232, 301):
                mode, count = {201: (0, 3), 202: (1, 3), 203: (1, 2),
                               231: (3, 2), 232: (3, 2), 301: (0, 1)}[code]
                if p[mode] == 1:
                    for i in range(count):
                        read_id("variable", p[mode + 1 + i])
                    self.gaps.add(f"{site}: indirect destination or selection")
            elif code in (125, 126, 127, 128, 331, 332, 342):
                offset = 1 if code == 125 else 2
                if p[offset]:
                    read_id("variable", p[offset + 1])
            elif code in (311, 312, 313, 314, 315, 316, 317, 318, 326):
                if p[0]:
                    read_id("variable", p[1])
                    self.gaps.add(f"{site}: indirect actor selection")
                if code not in (313, 314, 318):
                    offset = 4 if code == 317 else 3
                    if p[offset]:
                        read_id("variable", p[offset + 1])
            elif code in (355, 655, 356, 357):
                self.gaps.add(f"{site}: script or plugin command")
            elif code not in PLAIN:
                self.gaps.add(f"{site}: unsupported command")

    def events(self, data):
        for number, info in indexed(load(data / "MapInfos.json"), "maps"):
            name = f"Map{number:03d}"
            scene = load(data / (name + ".json"))
            for eid, event in indexed(scene["events"], name):
                owner = f"map:{number}/event:{eid}"
                self.consumers.add(owner)
                for index, page in enumerate(event["pages"], 1):
                    site = f"{owner}/page:{index}"
                    cond = page["conditions"]
                    for field, kind in (("switch1", "switch"), ("switch2", "switch"),
                                        ("variable", "variable"), ("selfSwitch", "self")):
                        if cond.get(field + "Valid"):
                            value = cond[field + ("Ch" if kind == "self" else "Id")]
                            self.ref(kind, value, "read", owner, site + "/" + field)
                    if page.get("moveType") == 3:
                        self.gaps.add(f"{site}: custom movement route")
                    self.commands(page["list"], owner, site)
        for number, event in indexed(load(data / "CommonEvents.json"), "common events"):
            owner = address("common", number)
            self.consumers.add(owner)
            if event["trigger"]:
                self.ref("switch", event["switchId"], "read", owner, owner + "/trigger")
            self.commands(event["list"], owner, owner)
        self.check_calls()

    def check_calls(self):
        # Iterative depth-first traversal keeps even long recursive chains bounded.
        done = set()
        for start in sorted(self.calls):
            if start in done:
                continue
            active = {start}
            stack = [(start, iter(self.calls[start]))]
            while stack:
                node, children = stack[-1]
                edge = next(children, None)
                if edge is None:
                    active.remove(node)
                    done.add(node)
                    stack.pop()
                    continue
                target, site = edge
                if target not in self.consumers:
                    self.conflicts.add(f"{site}: missing {target}")
                elif target in active:
                    self.gaps.add(f"{site}: recursive call to {target}")
                elif target not in done:
                    active.add(target)
                    stack.append((target, iter(self.calls.get(target, []))))


def scan():
    if not Path("game.rmmzproject").is_file() or Path("project.godot").exists():
        raise ValueError("expected an MZ project root")
    result = Scan()
    data = Path("data")
    system = load(data / "System.json")
    for kind in ("switch", "variable"):
        names = system["switches" if kind == "switch" else "variables"]
        if not isinstance(names, list) or not names:
            raise ValueError(f"invalid {kind} database")
        result.ids[kind] = dict(limit=len(names)-1, named={
            str(i): name for i, name in enumerate(names) if i and name
        }, reserved=[])
    result.events(data)
    plugins = Path("js/plugins.js")
    if plugins.exists():
        match = re.search(r"var\s+\$plugins\s*=\s*(\[.*\])\s*;?\s*$", read(plugins), re.S)
        if not match:
            result.gaps.add("unrecognized plugin configuration")
        else:
            for plugin in json.loads(match[1]):
                if plugin["status"]:
                    result.gaps.add(f"active plugin: {plugin['name']}")
    else:
        result.gaps.add("missing js/plugins.js")
    return result
