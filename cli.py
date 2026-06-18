import sys
import json
import time
import argparse
from pathlib import Path

BASE_DIR = Path.home() / ".ai-status-light"
STATUS_DIR = BASE_DIR / "status"

AGENT_NAMES = [
    "mimo", "hermes", "codex", "claude", "copilot", "cursor",
    "windsurf", "aider", "bolt", "cline", "roo", "continue",
    "cody", "devin", "openhands", "junie", "tabnine", "amazonq",
]

VALID_STATES = ["running", "waiting", "done", "error", "idle"]


def main():
    parser = argparse.ArgumentParser(description="AI Status Light - CLI")
    sub = parser.add_subparsers(dest="command")

    p_set = sub.add_parser("set", help="Set agent status")
    p_set.add_argument("agent", help="Agent name")
    p_set.add_argument("state", choices=VALID_STATES)
    p_set.add_argument("-m", "--message", default="", help="Status message")

    p_reset = sub.add_parser("reset", help="Reset all agents")
    p_list = sub.add_parser("list", help="List agent statuses")
    p_clear = sub.add_parser("clear", help="Clear agent status file")
    p_clear.add_argument("agent", help="Agent name")

    args = parser.parse_args()

    if args.command == "set":
        STATUS_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "state": args.state,
            "message": args.message,
            "updated_at": time.time(),
        }
        with open(STATUS_DIR / f"{args.agent}.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"{args.agent} -> {args.state}")

    elif args.command == "reset":
        if STATUS_DIR.exists():
            for f in STATUS_DIR.glob("*.json"):
                f.unlink()
        print("All statuses cleared")

    elif args.command == "clear":
        target = STATUS_DIR / f"{args.agent}.json"
        if target.exists():
            target.unlink()
            print(f"Cleared {args.agent}")
        else:
            print(f"No status file for {args.agent}")

    elif args.command == "list":
        if not STATUS_DIR.exists():
            print("No active agents")
            return
        for f in sorted(STATUS_DIR.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding='utf-8'))
                name = f.stem
                state = data.get("state", "?")
                msg = data.get("message", "")
                print(f"  {name}: {state}" + (f" ({msg})" if msg else ""))
            except:
                pass

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
