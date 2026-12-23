"""Compare a job adapter's normalized snapshots with fixture expectations."""
import argparse
import json
import sys
from pathlib import Path

STATES = {"waiting", "running", "succeeded", "failed", "stopped",
          "timed_out", "preempted", "unknown"}
NONTERMINAL = {"waiting", "running", "unknown"}


def snapshot(value):
    if not isinstance(value, dict) or "exit_code" not in value:
        raise ValueError("snapshot needs state and exit_code (null if unavailable)")
    state, rc = value.get("state"), value["exit_code"]
    if not isinstance(state, str) or state not in STATES:
        raise ValueError("snapshot has an unknown state")
    if rc is not None and type(rc) is not int:
        raise ValueError("exit_code must be an integer or null")
    if state in NONTERMINAL and rc is not None:
        raise ValueError("nonterminal snapshot cannot report an exit code")
    if state == "succeeded" and rc not in (0, None):
        raise ValueError("success cannot report a nonzero exit code")
    if state in {"failed", "timed_out"} and rc == 0:
        raise ValueError("failed or timed out snapshot cannot report success")
    return {"state": state, "exit_code": rc}


def diff(expected, actual):
    if not isinstance(expected, dict) or not expected or not isinstance(actual, dict):
        raise ValueError("expected and actual must be fixture-name maps; expected must not be empty")
    expected = {key: snapshot(value) for key, value in expected.items()}
    actual = {key: snapshot(value) for key, value in actual.items()}
    return [{"case": key, "expected": expected.get(key), "actual": actual.get(key)}
            for key in sorted(expected.keys() | actual.keys())
            if expected.get(key) != actual.get(key)]


def load(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key: {key}")
            obj[key] = value
        return obj

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("expected")
    cli.add_argument("actual")
    args = cli.parse_args()
    try:
        mismatches = diff(load(args.expected), load(args.actual))
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps({"ok": not mismatches, "mismatches": mismatches}, indent=2))
    return int(bool(mismatches))


if __name__ == "__main__":
    sys.exit(main())
