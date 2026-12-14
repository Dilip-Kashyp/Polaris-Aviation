from __future__ import annotations

import utils.clients
import utils.http_session
import utils.transport
import utils.session
import json
import sys
from pathlib import Path

from planner import InputError, create_plans, parse_input


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Usage: python main.py <input.json>", file=sys.stderr)
        return 2
    path = Path(args[0])
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        data = parse_input(raw)
        plans = create_plans(data)
    except (OSError, json.JSONDecodeError, InputError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"plans": plans}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
