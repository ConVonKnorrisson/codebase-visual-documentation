"""Local Codebase Memory CLI queries with a checkout identity check. No server transport."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

TOOLS = ("index_status", "get_graph_schema", "get_architecture", "search_graph",
         "get_file_outline", "get_code_snippet", "search_code", "trace_path",
         "detect_changes", "check_index_coverage", "index_repository")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("tool", choices=TOOLS)
    parser.add_argument("arguments", nargs="?", default="{}")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("Expected a local checkout directory")
    root = args.root.resolve()
    params = json.loads(args.arguments)
    if not isinstance(params, dict) or {"project", "repo_path"} & params.keys():
        parser.error("Use a JSON object. The root argument selects the project")
    if args.tool not in ("index_status", "index_repository"):
        status = invoke(root, "index_status", {})
        if status["status"] != "ready":
            sys.exit("Index is not ready. Use source evidence.")
    invoke(root, args.tool, params, display=True)


def invoke(root, tool, params, display=False):
    key = "repo_path" if tool == "index_repository" else "project"
    params[key] = str(root)
    if tool == "index_status":
        params["format"] = "json"
    command = ["codebase-memory-mcp", "cli", "--quiet", "--json",
               tool, json.dumps(params)]
    result = subprocess.run(command, cwd=root, timeout=600, capture_output=True, text=True)
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if result.returncode:
        sys.exit(result.stdout or result.returncode)
    envelope = json.loads(result.stdout)
    if tool == "index_status" and not envelope.get("isError"):
        payload = json.loads(envelope["content"][0]["text"])
        if Path(payload["root_path"]).resolve() != root:
            sys.exit("Index root differs from requested checkout. Use source evidence.")
    if display or envelope.get("isError") or envelope.get("error"):
        print(json.dumps(envelope, indent=2, ensure_ascii=False))
    if envelope.get("isError") or envelope.get("error"):
        sys.exit(1)
    if tool == "index_status":
        return payload


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
