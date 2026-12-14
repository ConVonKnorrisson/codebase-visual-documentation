"""Read-only editorial checks for a handbook's declared visual inventory."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

ALIASES = {
    "mermaid-diagrams": "mermaid", "mermaid-cli": "mermaid", "mmdc": "mermaid",
    "mmd": "mermaid", "d2-diagrams": "d2", "dot": "graphviz", "viz.js": "graphviz",
    "excalidraw-diagram": "excalidraw", "manimce-best-practices": "manim",
}
FORMATS = {".dot": "graphviz", ".gv": "graphviz", ".d2": "d2", ".mmd": "mermaid",
           ".mermaid": "mermaid", ".excalidraw": "excalidraw"}
FIELDS = "domain question purpose form tool why source output".split()


def normal(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a nonempty string")
    return " ".join(value.casefold().split())


def tool(value):
    key = normal(value)
    return ALIASES.get(key, key)


def inspect_plan(path, check_files):
    plan = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(plan, dict) or not isinstance(plan.get("excluded"), list):
        raise ValueError("expected an object with an excluded list")
    excluded = {tool(x) for x in plan["excluded"]}
    entries = plan.get("visuals")
    if not isinstance(entries, list) or not entries:
        raise ValueError("expected a nonempty visuals list")
    root = path.resolve().parent
    groups = defaultdict(list)
    scanned = set()
    registered = set()
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"visual {index} must be an object")
        row = {k: normal(entry.get(k)) for k in FIELDS}
        row["tool"] = tool(row["tool"])
        detected = {row["tool"]}
        for key in ("source", "output"):
            relative = Path(entry[key])
            target = (root / relative).resolve()
            if relative.is_absolute() or not target.is_relative_to(root):
                raise ValueError(f"visual {index} path outside plan directory")
            registered.add(target)
            suffix = target.suffix.lower()
            if suffix in FORMATS:
                detected.add(FORMATS[suffix])
            if check_files:
                if not target.is_file() or not target.stat().st_size:
                    raise ValueError(f"missing or empty file: {relative}")
                if suffix in {".md", ".mdx", ".markdown"} and target not in scanned:
                    scanned.add(target)
                    fences = re.findall(r"^[ \t]*(?:`{3,}|~{3,})[ \t]*([\w.-]+)",
                                        target.read_text(encoding="utf-8"), re.M)
                    detected.update(tool(x) for x in fences)
        if excluded & detected:
            raise ValueError(f"visual {index} uses excluded tools: {sorted(excluded & detected)}")
        expected = FORMATS.get(Path(entry["source"]).suffix.lower())
        if expected and expected != row["tool"]:
            raise ValueError(f"visual {index} source indicates {expected}, declared {row['tool']}")
        groups[row["domain"]].append(row)
    if check_files:
        # Limit discovery to the explicitly selected handbook, never a checkout parent.
        for target in root.rglob("*"):
            if target.suffix.lower() in FORMATS and target.is_file() and target.resolve() not in registered:
                raise ValueError(f"unregistered diagram source: {target.relative_to(root)}")
    return groups


def report(label, rows, whole=False):
    issues = []
    count = len(rows)
    diverse = len({r["purpose"] for r in rows}) > 1
    print(f"{label} ({count})")
    for field in ("tool", "form"):
        counts = Counter(r[field] for r in rows)
        print("  " + field + " · " + ", ".join(f"{k}={n}" for k,n in counts.most_common()))
        top, n = counts.most_common(1)[0]
        if count >= 3 and (whole or diverse) and len(counts) == 1:
            issues.append(f"one {field} ({top}) across all {count} visuals")
        elif count >= 5 and diverse and 4 * n >= 3 * count:
            issues.append(f"{top} accounts for {n}/{count} across different reader tasks")
    for issue in issues:
        print("  REVIEW", issue)
    return bool(issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--check-files", action="store_true")
    args = parser.parse_args()
    try:
        groups = inspect_plan(args.plan, args.check_files)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Invalid visual plan: {error}", file=sys.stderr)
        return 2
    pending = report("Handbook", [r for rows in groups.values() for r in rows], True)
    if len(groups) > 1:
        for name, rows in sorted(groups.items()):
            pending |= report(name, rows)
    return int(pending)


if __name__ == "__main__":
    sys.exit(main())
