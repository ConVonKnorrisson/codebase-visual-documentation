"""Compare reviewed views with their local evidence, dependencies and outputs."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from functools import lru_cache
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def files(base, pattern):
    parts = pattern.split("/")
    if any(part in ("", ".", "..", ".git", "**") for part in parts):
        raise ValueError(f"Use bounded relative paths without recursive wildcards: {pattern}")
    paths = [base]
    for part in parts:
        found = []
        for folder in paths:
            if not folder.is_dir():
                continue
            for path in folder.glob(part):
                if path.is_symlink():
                    raise ValueError(f"Symlink outside review policy: {path}")
                found.append(path)
        paths = found
    return sorted(paths)


@lru_cache(None)
def fingerprint(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--review", nargs="+", metavar="VIEW")
    args = parser.parse_args()
    manifest = args.manifest.resolve(strict=True)
    directory = manifest.parent
    lock = manifest.with_suffix(".reviewed.json")
    if lock.is_symlink():
        raise ValueError("Review file cannot be a symlink")
    config = read(manifest)
    previous = read(lock) if lock.exists() else {}
    repos, views = config["repos"], config["views"]
    if not views or not repos:
        raise ValueError("Provide repositories and views")
    roots = {}
    for key, info in repos.items():
        paths = files(directory, info["root"]) if info["root"] != "." else [directory]
        if len(paths) != 1 or not paths[0].is_dir() or info["root"] != str(paths[0].relative_to(directory)):
            raise ValueError(f"Missing or ambiguous repository {key}")
        roots[key] = paths[0]

    current, active, blocked = {}, set(), set()

    def visit(name):
        if name in current:
            return current[name]
        if name in active:
            raise ValueError(f"Dependency cycle at {name}")
        active.add(name)
        view = views[name]
        dependencies = {dep: visit(dep) for dep in view.get("depends", [])}
        if blocked.intersection(dependencies):
            blocked.add(name)
        data = {}
        for field in ("inputs", "outputs"):
            patterns = view[field]
            if not isinstance(patterns, list) or not patterns:
                raise ValueError(f"{name} needs {field}")
            for ref in patterns:
                repo, pattern = ref.split(":", 1)
                paths = [p for p in files(roots[repo], pattern) if p.is_file()]
                if not paths:
                    print("MISSING", name, ref)
                    blocked.add(name)
                for path in paths:
                    if path in (lock, manifest):
                        raise ValueError("Exclude review state and manifest from file patterns")
                    data[str(path.relative_to(directory))] = fingerprint(path)
                data["repo:" + repo] = repos[repo]
        active.remove(name)
        current[name] = digest([view, dependencies, data, config.get("style")])
        return current[name]

    for name in sorted(views):
        visit(name)
    changed = {n for n in current if current[n] != previous.get(n)} | blocked
    retired = set(previous) - set(current)
    if args.review:
        selected = set(args.review)
        unknown = selected - (set(current) | retired)
        if unknown or selected & blocked:
            raise ValueError(f"Unknown or incomplete views: {sorted(unknown | (selected & blocked))}")
        for name in selected - retired:
            pending = set(views[name].get("depends", [])) & changed - selected
            if pending:
                raise ValueError(f"Review prerequisites of {name} first: {sorted(pending)}")
        for name in selected:
            if name in current:
                previous[name] = current[name]
            else:
                previous.pop(name)
        with tempfile.NamedTemporaryFile(mode="w", dir=directory, delete=False) as out:
            json.dump(previous, out, sort_keys=True, indent=2)
            out.write("\n")
        os.replace(out.name, lock)
        changed -= selected
        retired -= selected
    for name in current:
        if name in changed:
            print("BLOCKED" if name in blocked else "REVIEW", name)
    for name in sorted(retired):
        print("RETIRED", name)
    print(f"{len(repos)} roots, {len(views)} views, {len(changed | retired)} pending")
    return int(bool(changed or retired))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        print("Invalid review configuration:", error, file=sys.stderr)
        sys.exit(2)
