"""Verify the direct-acceptance browser route using independent expectations."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "distribution/studio/mcp"))
from check_exit import Mismatch, expect


DIRECT = [
    (1, 0, False, ""),
    (1, 0, False, "Find the parcel?"),
    (1, 2, False, "Accepted"),
    (1, 2, False, "Any news?"),
    (2, 2, False, ""),
    (2, 2, True, "Your parcel went north"),
    (1, 2, True, ""),
    (1, 3, True, "Report received"),
    (1, 3, True, "Already delivered"),
    (2, 3, True, ""),
    (2, 3, True, "The keeper knows"),
    (2, 3, True, "Clock running"),
    (2, 3, True, ""),
]


def verify(stream):
    for index, (scene, state, clue, text) in enumerate(DIRECT):
        line = next(stream, "")
        if not line.startswith("{"):
            raise ValueError(f"step {index}: missing observation")
        record = json.loads(line)
        if not isinstance(record.get("inputs"), list) or not record["inputs"]:
            raise ValueError(f"step {index}: missing inputs")
        expect(f"step {index}", record.get("actual"),
               dict(map=scene, state=state, clue=clue, text=text))
    if next(stream, "").strip() != "PASS direct" or next(stream, None) is not None:
        raise ValueError("missing final confirmation or extra evidence")


if __name__ == "__main__":
    try:
        verify(sys.stdin)
    except Mismatch as error:
        print("FAIL", error)
        sys.exit(1)
    except (ValueError, AttributeError) as error:
        print("UNVERIFIED", error)
        sys.exit(2)
    print("PASS direct acceptance and return")
