"""Generate the gated exit inputs or verify a run_playtest JSON result."""
import argparse
import json
import sys


def route():
    steps = [dict(action="load", mapId=1, x=8, y=6)]
    for direction in ("up", "left", "right"):
        steps.append(dict(action="walk", direction=direction, steps=1))
        if direction != "up":
            steps.append(dict(action="press", button="up"))
        steps.extend([dict(action="press", button="ok"), dict(action="wait", ms=1200)])
        if direction != "right":
            steps.append(dict(action="advanceText", maxMs=5000))
    return steps


class Mismatch(Exception):
    pass


def expect(label, actual, expected, *, evidence=False):
    if not isinstance(actual, dict):
        raise ValueError(f"{label}: expected an object, observed {actual!r}")
    for key, value in expected.items():
        seen = actual.get(key)
        if type(seen) is not type(value) or seen != value:
            error = ValueError if evidence or type(seen) is not type(value) else Mismatch
            raise error(f"{label}.{key}: expected {value!r}, observed {seen!r}")


def position(x, y):
    return dict(mapId=1, x=x, y=y)


def verify(result):
    if not isinstance(result, dict) or not isinstance(result.get("steps"), list):
        raise ValueError(f"expected steps, observed {str(result)[:200]}")
    steps = result["steps"]
    walks = {1: ((8, 6), (8, 5)), 5: ((8, 5), (7, 5)), 10: ((7, 5), (8, 5))}
    messages = {4: "Exit locked.", 9: "Exit unlocked."}
    inputs = route()
    for i, request in enumerate(inputs):
        label = f"step {i}"
        if i >= len(steps):
            raise ValueError(f"{label}: expected {request['action']}, missing step")
        step = steps[i]
        expect(label, step, dict(index=i, action=request["action"]), evidence=True)
        if step.get("ok") is not True:
            raise ValueError(f"{label}: expected success, observed {step.get('error', step)}")
        if i == 0:
            expect(label, step.get("state"), dict(position(8, 6), scene="Scene_Map"))
        elif i in walks:
            start, end = walks[i]
            expect(label + ".from", step.get("from"), position(*start))
            expect(label, step, {"walked": 1})
            expect(label + ".to", step.get("to"), position(*end))
        elif i in messages:
            expect(label, step, {"stoppedAt": "idle"}, evidence=True)
            expect(label, step, {"lines": [messages[i]]})
    if len(steps) != len(inputs):
        raise ValueError(f"expected {len(inputs)} steps, observed {len(steps)}")
    if result.get("ok") is not True:
        raise ValueError(f"expected tool success, observed {result.get('error', 'no success flag')}")
    expect("finalState", result.get("finalState"), dict(position(12, 6), scene="Scene_Map"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--steps", action="store_true")
    source.add_argument("result", nargs="?", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    if args.steps:
        print(json.dumps(route(), indent=2))
        return 0
    try:
        verify(json.load(args.result))
    except Mismatch as error:
        print("FAIL:", error, file=sys.stderr)
        return 1
    except (ValueError, OSError) as error:
        print("UNVERIFIED:", error, file=sys.stderr)
        return 2
    print("PASS: locked, unlocked, arrived on map 1 at (12,6)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
