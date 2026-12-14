# Dependencies and upstream repositories

[Back to the quick start](../README.md) · [Visual guide](visual-guide.md) · [CLI evidence workflow](memory.md)

Choose the output first. For a Markdown walkthrough with a bundled illustration, Python is enough. For a rendered sequence diagram, add Mermaid CLI and a browser. Installing this repository's npm dependencies enables the chart helper only.

## Core tools

| Tool and source | When you need it |
|---|---|
| [Python](https://github.com/python/cpython) 3.10+ | Required for the [impact checker](../scripts/impact.py), [graph helper](../scripts/memory.py) and the bundled illustration workflow. No pip packages are required for those scripts. |
| [Git](https://github.com/git/git) | Clone the skill, inspect revisions and compare source changes. An extracted archive also works for the skill files. |
| [ripgrep](https://github.com/BurntSushi/ripgrep) | Optional source searches. Git grep or direct file inspection can serve the same purpose. |
| [Codebase Memory](https://github.com/DeusData/codebase-memory-mcp) · [Releases](https://github.com/DeusData/codebase-memory-mcp/releases) | Recommended for structural analysis. Use the standalone CLI. If unavailable, inspect source and record the coverage gap. |
| [Node.js](https://github.com/nodejs/node) and [npm](https://github.com/npm/cli) | Only for JavaScript-based rendering and build steps. Node 24+ is the common baseline for the examples. |
| [VS Code](https://github.com/microsoft/vscode) with GitHub Copilot or [Codex](https://github.com/openai/codex) | Choose an agent host. See the [Agent Skills specification](https://github.com/agentskills/agentskills) for the portable format. |

In the commands below, set `S` to the absolute path of **this skill** as shown in the [installation instructions](../README.md#install-the-skill). Run rendering examples from a writable project output directory. Supply files you trust. Commands that install packages are manual setup steps and can require network access. Keep any local virtual environments and dependency folders out of shared documentation.

## Codebase Memory CLI

The executable includes `mcp` in its name. The helper invokes its one-shot `cli` subcommand only. No client integration or server registration is needed. Version 0.13.0 was tested.

```sh
codebase-memory-mcp cli --help
python3 -B "$S/scripts/memory.py" /absolute/path/to/checkout index_status
```

The helper checks the returned root before querying a repository. A nested directory may resolve to a parent index. If the root differs, use source evidence. Follow [the CLI workflow](memory.md) for authorised indexing, pagination and coverage checks.

## Visual tools

The companion skills below are optional authoring guidance from separate repositories. They have their own licences and may assume different editor paths. Use local executables and the [visual conventions](visual-guide.md) directly when a companion skill is absent. Only Illustrastra is bundled in full.

### D2

[Engine](https://github.com/d2lang/d2) · [Binary releases](https://github.com/d2lang/d2/releases) · [Companion skill](https://github.com/fanzhengxing/d2-diagrams)

Put the appropriate release executable on PATH. Keep the editable D2 file alongside the SVG.

```sh
d2 --version
d2 architecture.d2 architecture.svg
```

### Mermaid

[Mermaid](https://github.com/mermaid-js/mermaid) · [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) · [Companion skill](https://github.com/softaworks/agent-toolkit/tree/main/skills/mermaid-diagrams)

For Markdown hosts with native support, a Mermaid code fence may suffice. For SVG export use a local CLI and [Puppeteer](https://github.com/puppeteer/puppeteer) with an existing Chrome or [Chromium](https://github.com/chromium/chromium) browser. The example skips the browser download. Set the executable path for your machine.

```sh
M="$HOME/.local/share/mermaid-cli"
npm install --prefix "$M" --ignore-scripts @mermaid-js/mermaid-cli
export PUPPETEER_EXECUTABLE_PATH="/absolute/path/to/chrome"
"$M/node_modules/.bin/mmdc" --version
"$M/node_modules/.bin/mmdc" -i trace.mmd -o trace.svg
```

### Graphviz

[Native Graphviz source on GitLab](https://gitlab.com/graphviz/graphviz) · [Downloads](https://graphviz.org/download/) · [Viz.js](https://github.com/mdaines/viz-js) · [Companion skill](https://github.com/liuarui/skillsmd/tree/main/graphviz)

The simplest route uses the native dot executable. Viz.js provides a WebAssembly alternative for an existing Node integration. This repository contains no Graphviz-specific JavaScript wrapper.

```sh
dot -V
dot -Tsvg dependencies.dot -o dependencies.svg
```

### Excalidraw

[Editor and library](https://github.com/excalidraw/excalidraw) · [Companion skill](https://github.com/coleam00/excalidraw-diagram-skill)

Keep editable .excalidraw JSON and export from a local editor. For automated screenshots, optional components include [Playwright for Python](https://github.com/microsoft/playwright-python), [React](https://github.com/react/react), [esbuild](https://github.com/evanw/esbuild) and a local browser. Check the renderer template for remote imports. Some upstream examples load the library from a CDN. Bundle it locally or use a static fallback before handling private diagrams.

### Vega-Lite

[Vega-Lite](https://github.com/vega/vega-lite) · [Vega](https://github.com/vega/vega) · [Included chart helper](../scripts/chart.mjs) · [Pinned dependencies](../package-lock.json)

This is the only route that uses this repository's npm manifest. Run the first command once in a fresh skill installation. npm ci replaces the target directory's node_modules. Use a new output filename for each render.

```sh
npm ci --prefix "$S" --ignore-scripts --no-audit --no-fund
node "$S/scripts/chart.mjs" "$S/assets/counts.vl.json" counts.svg
```

The [sample](../assets/counts.vl.json) uses synthetic inline data. The helper rejects URLs, links and image marks. Use trusted specifications. Keep a text table beside the chart.

### Illustrastra

[Bundled guide](../bundled/illustrastra/GUIDE.md) · [Source](../bundled/illustrastra/scripts/illustrastra) · [Examples](../bundled/illustrastra/examples) · [Tests](../bundled/illustrastra/tests)

No separate checkout or third-party Python package is needed. The runner, geometry and export references, examples, tests and UI metadata travel together. The original instructions use GUIDE.md to avoid duplicate skill discovery. See the [verification commands](../README.md#verify-a-fresh-installation).

### Visualize

[Project and skill](https://github.com/Aaryan1524/Visualize) · [pnpm](https://github.com/pnpm/pnpm) · [Three.js](https://github.com/mrdoob/three.js) · [KaTeX](https://github.com/KaTeX/KaTeX)

Keep its source, scripts, examples and lockfile together. In the Visualize checkout use Node 24+ and `pnpm install --frozen-lockfile` during setup. Browser checks use local Chrome or Chromium. Prefer silent examples with local assets. Avoid narration that requires downloading models at runtime.

### Isogram

[Project and skill](https://github.com/mtblck/isogram) · [Playwright](https://github.com/microsoft/playwright) · [FFmpeg](https://github.com/FFmpeg/FFmpeg)

Keep assets, scripts, references and examples together. Run `python3 scripts/build.py --help` from the Isogram checkout. The Python builder creates a local HTML preview. Optional headless and video exports can require Node, Playwright, Chromium and FFmpeg. Supply a still or step sheet for readers who prefer reduced motion.

### Manim

[Manim Community](https://github.com/ManimCommunity/manim) · [Companion skill](https://github.com/adithya-s-k/manim_skill/tree/main/skills/manimce-best-practices) · [Platform setup](https://docs.manim.community/en/stable/installation.html)

Use a dedicated Python environment. A Python 3.12 example follows. [uv](https://github.com/astral-sh/uv) is an optional environment manager.

```sh
V="$HOME/.local/share/manim-venv"
python3.12 -m venv "$V"
"$V/bin/python" -m pip install manim
"$V/bin/manim" --version
```

Native build requirements vary by operating system and wheel availability. Consult the platform instructions for [Cairo](https://gitlab.freedesktop.org/cairo/cairo), [Pango](https://gitlab.gnome.org/GNOME/pango), pkg-config, [Pycairo](https://github.com/pygobject/pycairo) and [ManimPango](https://github.com/ManimCommunity/ManimPango). Use a TeX distribution with [LaTeX](https://github.com/latex3/latex2e) and [dvisvgm](https://github.com/mgieseki/dvisvgm) for MathTex. Basic scenes can use plain text. FFmpeg is useful for separate video conversion.

## Scope of this list

These links cover direct tools and common supporting libraries. The npm lockfile records exact transitive chart dependencies. The skill does not use Kroki, a Vega MCP server or Docker. The FolderView example's existing process atlas has its own authoring stack, including [Diagrams](https://github.com/mingrammer/diagrams), [Python Graphviz](https://github.com/xflr6/graphviz), [Graphviz WASM](https://github.com/hpcc-systems/hpcc-js-wasm) and [SwiftSyntax](https://github.com/swiftlang/swift-syntax). Those tools are specific to rebuilding that atlas.
