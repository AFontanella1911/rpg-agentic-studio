"""Audit a game's declared story dependencies and their native MZ references."""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import mz


REGISTRY = Path("docs/world-state.json")


def allowed(value, choices):
    return any(type(value) is type(item) and value == item for item in choices)


def rules(registry, conflicts):
    if type(registry["version"]) is not int or registry["version"] != 1:
        raise ValueError("unsupported registry version")
    states = registry["states"]
    if not isinstance(states, dict) or not isinstance(registry["transitions"], list):
        raise ValueError("expected a states object and a transitions array")
    for key, state in states.items():
        if not key or ":" in key or key == "consumers":
            raise ValueError(f"invalid state key {key!r}")
        values = state["values"]
        if not isinstance(state["readers"], list) or not isinstance(state["owner"], str):
            raise ValueError(f"{key}: expected one owner and a readers array")
        if not isinstance(values, list) or not values or len(set(values)) != len(values):
            conflicts.add(f"{key}: empty or duplicate values")
        if not allowed(state["default"], values):
            conflicts.add(f"{key}: invalid default")
        if not all(isinstance(state[field], str) and state[field].strip()
                   for field in ("persistence", "reset")):
            conflicts.add(f"{key}: missing persistence or reset rule")
    seen = set()
    edges = []
    for transition in registry["transitions"]:
        label = transition["id"]
        quest = transition["quest"]
        if label in seen:
            conflicts.add(f"duplicate transition {label}")
        seen.add(label)
        if quest not in states:
            conflicts.add(f"{label}: missing quest {quest}")
            continue
        for field, role in (("from", "source"), ("to", "target")):
            if not allowed(transition[field], states[quest]["values"]):
                conflicts.add(f"{label}: invalid {role} for {quest}")
        for key, value in transition["requires"].items():
            if key not in states or not allowed(value, states[key]["values"]):
                conflicts.add(f"{label}: missing or invalid prerequisite {key}={value!r}")
            elif key == quest and value != transition["from"]:
                conflicts.add(f"{label}: prerequisite conflicts with source state {quest}")
            else:
                edges.append((key, quest, f"{label} requires {key}={value!r}"))
    return edges


def binding(key, config, values, scan):
    kinds = set(config) & {"switch", "variable", "self"}
    if len(kinds) != 1:
        scan.conflicts.add(f"{key}: ambiguous or missing binding")
        return None
    kind = kinds.pop()
    if kind == "variable":
        mapping = config["values"]
        if (not all(isinstance(v, str) for v in values) or set(mapping) != set(values)
                or any(type(n) is not int for n in mapping.values())
                or len(set(mapping.values())) != len(mapping)):
            scan.conflicts.add(f"{key}: invalid variable values")
    elif not all(allowed(v, values) for v in (False, True)) or len(values) != 2:
        scan.conflicts.add(f"{key}: expected boolean values")
    if kind == "self":
        number, event, letter = config[kind]
        owner = mz.address("map", number) + "/" + mz.address("event", event)
        if owner not in scan.consumers:
            scan.conflicts.add(f"{key}: missing {owner}")
        return mz.local(owner, letter)
    number = config[kind]
    address = mz.address(kind, number)
    scan.ids[kind]["reserved"].append(number)
    if number > scan.ids[kind]["limit"]:
        scan.conflicts.add(f"{key}: {address} outside database")
    return address


def reconcile(registry, scan):
    states = registry["states"]
    table = registry["mz"]
    consumers = table["consumers"]
    assigned = {}
    locations = {}
    edges = []
    for name, location in consumers.items():
        if location in locations:
            scan.conflicts.add(f"ambiguous consumer {location}: {locations[location]} and {name}")
        locations[location] = name
        if location not in scan.consumers:
            scan.conflicts.add(f"{name}: missing consumer {location}")
    for extra in set(table) - set(states) - {"consumers"}:
        scan.conflicts.add(f"{extra}: binding without state")
    for key, state in states.items():
        address = binding(key, table.get(key, {}), state["values"], scan)
        if address is None:
            continue
        if address in assigned:
            scan.conflicts.add(f"duplicate binding {address}: {assigned[address]} and {key}")
        assigned[address] = key
        for mode, names in (("write", [state["owner"]]), ("read", state["readers"])):
            expected = set()
            for name in names:
                if name not in consumers:
                    scan.conflicts.add(f"{key}: unknown consumer {name}")
                    continue
                expected.add(consumers[name])
                if mode == "read":
                    edges.append((key, consumers[name], f"declared reader {name}"))
            observed = set()
            for ref in scan.references.get(address, []):
                if ref["mode"] != mode:
                    continue
                observed.add(ref["owner"])
                if mode == "read":
                    edges.append((key, ref["owner"], f"observed {address} at {ref['site']}"))
                if ref["owner"] not in expected:
                    role = "unexpected writer" if mode == "write" else "undeclared reader"
                    who = sorted(n for n, loc in consumers.items() if loc == ref["owner"])
                    scan.conflicts.add(f"{key} {address}: {role} {who} at {ref['site']}, expected {names}")
            for location in expected - observed:
                scan.conflicts.add(f"{key} {address}: missing {mode} at {location}")
    return edges


def trace(start, edges):
    graph = defaultdict(lambda: defaultdict(set))
    for source, target, reason in edges:
        graph[source][target].add(reason)
    paths = {start: []}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for target, reasons in sorted(graph[node].items()):
            if target not in paths:
                step = dict(source=node, target=target, evidence=sorted(reasons))
                paths[target] = paths[node] + [step]
                queue.append(target)
    del paths[start]
    return paths


def analyze(action, key):
    scan = mz.scan()
    result = {}
    if REGISTRY.exists() or REGISTRY.is_symlink() or action != "scan":
        registry = mz.load(REGISTRY)
        edges = rules(registry, scan.conflicts)
        readers = reconcile(registry, scan)
        if key is not None:
            if key not in registry["states"]:
                raise ValueError(f"unknown state {key}")
            if action == "dependencies":
                edges = [(b, a, reason) for a, b, reason in edges]
            else:
                edges.extend(readers)
                for caller, calls in scan.calls.items():
                    edges.extend((target, caller, f"called at {site}") for target, site in calls)
            result["paths"] = trace(key, edges)
    for kind, group in scan.ids.items():
        group["reserved"] = sorted(set(group["reserved"]))
        used = set(group["reserved"]) | set(map(int, group["named"]))
        group["candidates"] = [i for i in range(1, group["limit"] + 1)
                               if i not in used and f"{kind}:{i}" not in scan.references]
    if action in ("scan", "validate"):
        result.update(ids=scan.ids, references=scan.references, calls=scan.calls)
    result.update(conflicts=sorted(scan.conflicts), unresolved=sorted(scan.gaps),
                  provisional=bool(scan.gaps or scan.conflicts))
    return result


def summary(result):
    if "ids" in result:
        for kind, group in result["ids"].items():
            print(f"{kind}: {len(group['named'])} named, {len(group['reserved'])} reserved, "
                  f"{len(group['candidates'])} candidates, first five {group['candidates'][:5]}")
    for target, path in result.get("paths", {}).items():
        print(target, " <- ", " / ".join(", ".join(step["evidence"]) for step in path))
    if result.get("paths") == {}:
        print("No matching dependency paths.")
    for label in ("conflicts", "unresolved"):
        items = result[label]
        print(f"{label}: {len(items)}")
        for item in items[:5]:
            print("  " + item)
    if result["provisional"]:
        print("Provisional result. Review --json before selecting IDs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("scan", "validate", "impact", "dependencies"))
    parser.add_argument("key", nargs="?")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if (args.action in ("impact", "dependencies")) != (args.key is not None):
            raise ValueError("only impact and dependencies require a state key")
        result = analyze(args.action, args.key)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, RecursionError) as exc:
        result = dict(conflicts=[], unresolved=[f"invalid input: {exc}"], provisional=True)
    if args.json:
        print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    else:
        summary(result)
    if result["unresolved"]:
        return 2
    return int(bool(result["conflicts"]))


if __name__ == "__main__":
    sys.exit(main())
