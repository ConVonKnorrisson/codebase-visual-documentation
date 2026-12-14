# Codebase Visual Documentation

A local Agent Skill for VS Code GitHub Copilot and Codex for building a linked engineering handbook across 10–100 repositories. Start with one cross-domain journey and expand the atlas as coverage improves. The skill has no MCP dependency. It ships no dependency installer, bootstrap command or automatic downloads.

## VS Code and GitHub Copilot

Use the personal folder `~/.copilot/skills/codebase-visual-documentation/` or the project folder `.github/skills/codebase-visual-documentation/`. Copy the skill files including scripts, assets, references and npm manifests. The agents/openai.yaml file is optional in VS Code. Use a trusted workspace and open Copilot Chat in Agent mode. Type `/codebase-visual-documentation` and add your request. If missing, reload the window and inspect Agent Customizations for discovery issues. See the [VS Code skill reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference).

For example, try `/codebase-visual-documentation Trace how an edit reaches storage. Save a Markdown walkthrough and accessible SVGs. Do not modify application code.`

Open the resulting Markdown file in Markdown Preview. Keep SVGs beside it so the guide works without a diagram extension. For multi-root projects specify the common workspace directory and the authorised checkout names. Run commands from that directory with S set to the absolute skill directory. Use terminal access for local tools. No MCP integration is required. Your editor's model provider and privacy settings still apply.

## Try it in Codex

> Use $codebase-visual-documentation to inventory the named checkouts in this workspace. Trace one order from submission to fulfilment. Write a domain map, a linked execution trace and a source-backed explanation for a new engineer. Keep unresolved links explicit.

> Use $codebase-visual-documentation to audit atlas.json after the billing API changed. Report stale pages and missing evidence without writing review state.

> Use $codebase-visual-documentation to refresh the affected views, preserve manual edits and verify the reading path from the overview to the handler.

Read [the workflow](SKILL.md), [visual conventions](references/visual-guide.md), [local graph queries](references/memory.md) and [maintenance instructions](references/maintenance.md). The sample manifest assumes orders, shipping and docs are siblings. Adapt it to your workspace before using it. The helper checks registered files only. The agent performs the interpretation and page edits when requested.

## Manual setup on another machine

For Codex copy this folder into ~/.codex/skills as codebase-visual-documentation. Use a fresh destination and omit node_modules. Restart the Codex session if discovery is stale. The examples below assume a POSIX shell. Resolve paths to your own installation. Review upstream packages before installing. Only install the routes you need. The maintenance checker needs Python 3.10+ and its standard library. Local source work uses Git and optionally ripgrep. Use Node 24+ for the JS routes. No Docker, account credentials, MCP configuration or hosted rendering is required.

~~~sh
S="$HOME/.copilot/skills/codebase-visual-documentation"
# For Codex or a project installation set S to that skill folder instead.
python3 --version
node --version
git --version
~~~

For graph-assisted discovery put the standalone [Codebase Memory executable](https://github.com/DeusData/codebase-memory-mcp) on PATH. Use an upstream release for your CPU and OS with one-shot CLI support. The tested version is 0.13.0. Skip its client installation and server setup. If unavailable, use source inspection. Check the binary with the following commands.

~~~sh
codebase-memory-mcp cli --help
python3 "$S/scripts/memory.py" /absolute/checkout index_status
~~~

## Visual tools

The nine routes are independent. Place specialist skill folders under the same user skills directory. Preserve references, templates, scripts and licences. Recreate virtual environments locally. Use the corresponding project repositories or your existing copies. Commands below are manual setup examples, never run by this skill.

| Tool | Local setup and verification |
|---|---|
| D2 | Use d2-diagrams and the [D2 release](https://github.com/d2lang/d2/releases) executable on PATH or in the skill's bin directory. Check d2 --version. |
| Mermaid | Use mermaid-diagrams, local Chrome or Chromium and @mermaid-js/mermaid-cli. Set PUPPETEER_EXECUTABLE_PATH for an existing browser. Verify mmdc --version. |
| Graphviz | Install Graphviz with dot on PATH or use the graphviz skill's render.mjs with @viz-js/viz. Check dot -V or render a small DOT graph. |
| Excalidraw | Use excalidraw-diagram to author JSON. The installed local export uses Python Playwright, Chrome and a bundled Excalidraw library. For a new installation use an offline Excalidraw editor or bundle @excalidraw/excalidraw locally. Verify the HTML contains no remote imports before exporting. |
| Vega-Lite | Install the Node libraries in this folder using the commands below. No specialist server is used. |
| Illustrastra | Fully included under [bundled/illustrastra](bundled/illustrastra/GUIDE.md). Keep this directory when copying. No separate installation needed. |
| Visualize | Use the visualize project with its source, examples and lockfile. Install with pnpm install --frozen-lockfile from that directory. Use local Chrome and silent examples. Skip narration and online features. |
| Isogram | Copy isogram with assets, scripts and examples. Run python3 scripts/build.py --help in its folder. Local Playwright and Chromium are optional for headless export. |
| Manim | Use manimce-best-practices. Install Python 3.12, Cairo, Pango, pkg-config and FFmpeg for your platform, then create a private environment as below. LaTeX and dvisvgm are optional for MathTex. |

~~~sh
# Vega-Lite, from the installed skill directory
cd "$S"
npm install --ignore-scripts --no-audit --no-fund
# Mermaid, when the skill does not already have a local CLI
npm install --prefix "$S/../mermaid-diagrams" --ignore-scripts @mermaid-js/mermaid-cli
# Manim, on a fresh installation
python3.12 -m venv "$S/../manimce-best-practices/.venv"
"$S/../manimce-best-practices/.venv/bin/python" -m pip install manim
~~~

For reproducibility retain the npm lockfile and use npm ci --ignore-scripts on subsequent clean installations. Installation may require package registry access. Documentation runs use preinstalled tools only.

## Included Illustrastra

The bundled Python package, runner, three examples, geometry and output guides, tests and UI metadata travel with this skill. The original skill instructions are named GUIDE.md to prevent duplicate skill discovery. Use a trusted scene and write to an authorised project directory.

~~~sh
I="$S/bundled/illustrastra"
PYTHONPATH="$I/scripts" python3 -B -m unittest discover -s "$I/tests"
python3 -B "$I/scripts/draw.py" "$I/examples/fold.py" -o fold.svg
~~~

## Local verification

Use a trusted inline-data Vega-Lite JSON file and a new output path. The chart helper rejects URLs, links and image marks. Prefer aggregated values. It is not a sandbox for untrusted code. The examples never publish documents.

~~~sh
node "$S/scripts/chart.mjs" "$S/assets/counts.vl.json" counts.svg
python3 "$S/scripts/impact.py" atlas.json
~~~

For missing dependencies use the fallback in the visual guide. Test a static export in the target handbook before relying on interactivity. For a portable checkout retain editable sources and static alternatives, not absolute workstation paths.
