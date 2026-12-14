# Codebase Memory through the CLI

Use Python 3.10+ and the local executable's one-shot cli mode only. The executable name includes mcp. No server configuration, client library, protocol transport or running MCP session is needed. If the binary is absent or incompatible, inspect local source with git grep or rg and record reduced coverage. Never invoke the executable without cli, manage a daemon, change account configuration or silently replace the CLI with another transport.

Pass an authorised checkout root as the first argument. The helper passes an absolute project path and prints the CLI's JSON envelope. Read content[].text, which may itself contain JSON. Use a fresh shell variable for each repo.

~~~sh
S="$HOME/.copilot/skills/codebase-visual-documentation"
# For Codex or a project installation set S to that skill folder instead.
repo="$PWD/orders"
python3 "$S/scripts/memory.py" "$repo" index_status '{"format":"json"}'
~~~

Confirm the returned root_path resolves exactly to the intended repository. A nested folder can select its parent index. If different, missing, stale or ambiguous, stop graph use for that root and switch to file evidence. If indexing is within scope, run the following explicitly, then recheck status.

~~~sh
python3 "$S/scripts/memory.py" "$repo" index_repository
~~~

Record index generation and revision separately. Check schemas once per relevant index. Adapt these examples to verified names. Use bounded searches and advance offset while has_more is true. Query both directions when tracing change impact.

~~~sh
python3 "$S/scripts/memory.py" "$repo" get_graph_schema
python3 "$S/scripts/memory.py" "$repo" search_graph '{"name_pattern":".*publish.*","limit":25,"offset":0}'
python3 "$S/scripts/memory.py" "$repo" trace_path '{"function_name":"publishOrder","direction":"both","depth":2}'
python3 "$S/scripts/memory.py" "$repo" check_index_coverage '{"paths":["src/orders.py","contracts/order.json"]}'
~~~

Check every candidate path in a batch per repo, including relevant scopes for negative claims. Confirm the generation is unchanged. Read actual source, tests and affected ranges for partial, skipped, stale, unknown or excluded coverage. Empty results alone cannot prove absence. Use detect_changes for local edits alongside the view checker. Match contracts across roots in the relationship register. Never assume the local graph spans other repos.
