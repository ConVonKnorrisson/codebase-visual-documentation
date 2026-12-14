# Codebase Visual Documentation

Build a visual engineering handbook for one codebase or a collection of 10–100 related repositories. Start with a reader's question, trace the answer to source, and keep the editable diagrams alongside the pages they explain.

[Dependency guide and upstream links](references/dependencies.md) · [Visual conventions](references/visual-guide.md) · [Maintenance workflow](references/maintenance.md) · [Skill instructions](SKILL.md)

**Start with Python 3.10+ and a local checkout.** Illustrastra is included. The maintenance checker and bundled illustration tools use the Python standard library. Add a renderer only when a page needs it. No MCP server, Docker, dependency installer or background watcher is required.

## Install the skill

Choose one destination for your editor. Use a fresh directory. These examples use a POSIX shell and Git. Alternatively, extract the repository archive into the same location. Keep `SKILL.md`, `scripts/`, `assets/`, `references/`, `bundled/` and the npm manifests together.

| Editor | Personal installation | Project installation | Invoke |
|---|---|---|---|
| VS Code with GitHub Copilot | `~/.copilot/skills/codebase-visual-documentation` | `.github/skills/codebase-visual-documentation` | `/codebase-visual-documentation` |
| Codex | `~/.codex/skills/codebase-visual-documentation` | `.agents/skills/codebase-visual-documentation` | `$codebase-visual-documentation` |

```sh
# Choose the destination before cloning.
S="$HOME/.copilot/skills/codebase-visual-documentation"
# For Codex instead, use the following assignment.
# S="${CODEX_HOME:-$HOME/.codex}/skills/codebase-visual-documentation"

git clone https://github.com/ConVonKnorrisson/codebase-visual-documentation.git "$S"
python3 --version
```

If you already have a checkout, set `S` to its absolute path for the commands below. In VS Code, open a trusted workspace and use Copilot Chat in Agent mode. If the command is missing, check Agent Customizations and reload the window. In Codex, start a new session if discovery is stale. See the [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) and [Codex skills guide](https://learn.chatgpt.com/docs/build-skills).

The workflow uses local files and terminal commands. Your editor's model provider and privacy settings still apply. Review external packages before installing them. During documentation runs the skill avoids hosted renderers and automatic downloads.

## Try one journey

**Copilot**

> /codebase-visual-documentation Trace how an edit reaches storage. Save a Markdown walkthrough and accessible SVGs. Show what happens when a write fails. Do not modify application code.

**Codex**

> Use $codebase-visual-documentation to trace an order from submission to fulfilment across orders and shipping. Write the handbook in docs. Link both ends of the handoff to source and mark any unverified steps.

For multi-root workspaces, name the authorised checkouts and the common parent directory. Start with one domain and expand after checking its boundaries. Open Markdown Preview in VS Code to inspect the resulting pages and adjacent SVGs.

## Build a handbook across many repositories

A useful handbook helps a reader find the owner, understand a handoff, diagnose a failure and verify a change. Start with one real journey. Compare alternative visual forms before applying a template across repositories.

> Use $codebase-visual-documentation across these 60 repositories. Exclude Mermaid. Pilot one ordering journey, compare normal and delayed delivery, and link each claim to code. Review the visual mix across domains before generating the remaining pages.

Use the [handbook playbook](references/handbook.md) and [example visual plan](assets/visual-plan.json). The example combines a D2 context map, Markdown actor timeline, Excalidraw comparison, Graphviz impact view and a diagnostic matrix. Adapt the choices to the evidence. A user exclusion applies across the whole job, including fallbacks.

Copy the plan into your handbook directory and replace the fictional rows. Run these read-only checks from that directory before scaling up and again after rendering.

```sh
python3 "$S/scripts/visual_review.py" visual-plan.json
python3 "$S/scripts/visual_review.py" visual-plan.json --check-files
```

The report flags repeated forms, overused tools and excluded renderers. A single format can be appropriate for a homogeneous reference set. Review the reader tasks before changing a figure.

## Choose a visual

| Reader question | Tool | Setup |
|---|---|---|
| Which service owns this operation? | D2 | [Architecture maps](references/dependencies.md#d2) |
| What happens next if it fails? | Mermaid | [Sequences and state machines](references/dependencies.md#mermaid) |
| Which modules depend on this one? | Graphviz | [Dependency graphs](references/dependencies.md#graphviz) |
| How should I think about this design? | Excalidraw | [Editable sketches](references/dependencies.md#excalidraw) |
| How do these measurements compare? | Vega-Lite | [Charts from local data](references/dependencies.md#vega-lite) |
| How do these layers fit together? | Illustrastra | [Bundled technical illustrations](references/dependencies.md#illustrastra) |
| What changes when I vary an input? | Visualize | [Interactive explanations](references/dependencies.md#visualize) |
| How does work move through the queue? | Isogram | [Animated pipelines](references/dependencies.md#isogram) |
| Why does this calculation work? | Manim | [Mathematical animation](references/dependencies.md#manim) |

The [dependency guide](references/dependencies.md) links the engines, companion skills and supporting libraries separately. When a tool is unavailable, use the [static alternatives](references/visual-guide.md).

## Verify a fresh installation

Run from an authorised output directory. This example needs only Python and the files in this repository.

```sh
I="$S/bundled/illustrastra"
PYTHONPATH="$I/scripts" python3 -B -m unittest discover -s "$I/tests"
python3 -B "$I/scripts/draw.py" "$I/examples/fold.py" -o fold.svg
```

Open `fold.svg` to inspect the result. Only run trusted Python scenes.

## Keep pages current

1. Copy [the example manifest](assets/atlas.json) to the common parent of your authorised checkouts. Replace the example roots, evidence paths, outputs and dependencies. The example assumes sibling folders named `orders`, `shipping` and `docs`.
2. From that parent directory run `python3 "$S/scripts/impact.py" atlas.json`. This is a read-only check. Exit 0 means no pending fingerprint changes, 1 means review is pending and 2 means the check could not complete.
3. Ask the agent to inspect the affected paths, refresh diagrams and preserve manual edits. Review the results before recording individual view IDs with `--review`. Keep the resulting review file with the manifest.

The checker tracks registered files and downstream views. It cannot discover every new dependency or validate the meaning of a diagram. See [maintenance and CI](references/maintenance.md), [local graph queries](references/memory.md), the [relationship register](assets/edges.csv) and the [example page](assets/page.md).
