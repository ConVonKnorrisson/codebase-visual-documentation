# Review an atlas

Review the [handbook mix](handbook.md) alongside evidence freshness. Keep the visual plan current after each batch. Check declared tools against editable files and inline diagrams. A clean fingerprint does not establish that a figure teaches the right lesson.

Keep atlas.json at a trusted common workspace root. Use stable IDs and relative roots for authorised checkouts and documentation. For disjoint workspaces use separate manifests and link their published contract evidence. Start from [the manifest](../assets/atlas.json), [edge register](../assets/edges.csv) and [example page](../assets/page.md). Replace all fictional content. Store a separate inventory with revisions, owners, domain, coverage and last review evidence. Avoid placing volatile timestamps or repository HEAD in shared metadata, which would flag unrelated changes.

- Each view names the concrete evidence it consumes in inputs and its page, editable source, accessible alternatives and exports in outputs. File references use repo-id:relative/path. Include relevant tests, lockfiles, routing and schemas. Use bounded globs like src/routes/*.ts for new matching files. Each pattern must match a file. Recursive **, parent traversal and symlinks are unsupported. Exclude private data, generated caches, the manifest and its review file.
- A view depends on another if it summarises its content. Use an acyclic graph, with overview depending on detail. Backlinks alone do not create dependencies. Increment style for a visual convention change. Split registers by domain if common inputs over-invalidate.
- For 10–100 roots batch source work by domain, maintain one stable inventory, and merge one reviewed batch at a time. Check manifests, route registries and new repositories for untracked boundaries at each refresh. A checksum cannot identify semantics, new files outside patterns, changed external services or omitted repos.

~~~sh
S="$HOME/.copilot/skills/codebase-visual-documentation"
# For Codex or a project installation set S to that skill folder instead.
python3 "$S/scripts/impact.py" atlas.json
~~~

Exit 0 means no pending fingerprint changes, 1 means pending review, 2 means invalid configuration or unreadable input. The first run lists every view. REVIEW includes downstream consumers. BLOCKED means a required file or dependency is missing. Compare the named sources to the last recorded evidence, check graph coverage and source, update the register, then regenerate affected figures and text. Inspect output changes before replacing any handwritten changes. Write renders to new files first. A changed input can leave an accurate diagram unchanged, but document that review decision.

Only after review, acknowledge explicit IDs. The command writes atlas.reviewed.json atomically beside the manifest. Keep it with the atlas under version control. It records content fingerprints, never raw source. Run a single writer. An exit of 1 after a partial review means the selected IDs were saved and others remain pending.

~~~sh
python3 "$S/scripts/impact.py" atlas.json --review handoff overview
python3 "$S/scripts/impact.py" atlas.json
~~~

For RETIRED views first reconcile incoming links and archive outputs under the project's rules. Acknowledge the retired ID the same way. The helper never deletes documentation. In CI use the read-only check only. Compare revisions and the actual contract surface separately. No scheduler or background watcher is installed.
