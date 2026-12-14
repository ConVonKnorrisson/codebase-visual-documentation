---
name: codebase-visual-documentation
description: Create, audit and maintain source-backed visual documentation for related codebases, especially 10–100 repositories. Use for architecture atlases, cross-repo onboarding, execution walkthroughs, visual engineering handbooks, consistent diagram sets and impact-based documentation refreshes. For one isolated diagram in a specified format use its specialist directly.
---

# Codebase visual documentation

Begin with the reader's next decision. A new engineer needs a route from a familiar action to its implementation. A maintainer needs the affected boundaries, owners and failure paths. Give each figure one question and a short answer that makes sense without the picture.

## Establish scope

- Honour the user's requested repositories, documentation host, edit permissions and each repository's instructions. Use existing indexes and conventions. Keep a shared atlas in an authorised docs location and link into canonical repo pages. Avoid replicated descriptions. Never infer permission to clone, publish or alter every checkout.
- For a new atlas, inventory the supplied roots first. Assign stable IDs independent of directory names. Record domain, responsibility, evidence for owner, revision or working-tree state, public contracts and coverage. Group by capability and trace journeys that cross groups. Keep unavailable roots and conflicting evidence visible.
- In audit mode report findings without updating pages or review records. For updates run the impact check in [maintenance](references/maintenance.md) first. For initial creation use the same guide to register inputs as you work. Use the helper only with a trusted manifest and authorised workspace.

## Build the evidence

Work one domain at a time. Read manifests, entry points, routing, contracts and tests before deep implementation. Use Codebase Memory exclusively via [the local CLI workflow](references/memory.md) and [scripts/memory.py](./scripts/memory.py) for structural exploration. This overrides any specialist's suggested MCP transport for Codebase Memory. Never call its MCP tools or start its server. Check status before discovery and coverage after identifying evidence paths. If CLI access fails, report the gap and use scoped source inspection. Use targeted source reads to verify edges, especially cross-repository ones. Distinguish a declared dependency from a runtime call. Match client and handler, producer and consumer, or migration and reader by contract and version. Label unmatched ends as unknown. Never convert a name match into a confirmed connection.

Keep a single glossary and relationship register. Each edge needs a stable ID, actor, verb, target, contract, delivery semantics, evidence on both ends and confidence. Link to repository-relative paths and symbols, or approved permalinks. Separate observed behaviour from inference and proposed design. Track provenance for numbers and exclude secrets, real customer data and private runtime payloads.

## Plan the whole handbook before rendering

For a handbook, multi-repo set or broad refresh, read [the handbook playbook](references/handbook.md) before loading any diagram specialist. Own the editorial choices across all batches. A specialist advises on its assigned figure only.

1. Record requested formats, exclusions and locally usable renderers. Apply exclusions to examples, fallbacks, generated source and embeds. Removing Mermaid does not select D2 for the rest of the project. Do not assume a restriction from a previous project.
2. Start from reader tasks. For each distinct question choose the evidence, then the visual form, then the tool. Compare at least two feasible forms for each new question type. Use the [visual plan](assets/visual-plan.json) as a template. Keep one plan across repositories, including decisions to reuse a figure or use prose instead.
3. Pilot one end-to-end journey before batch generation. Show how to locate a component, trace a handoff, diagnose failure and verify a change. For mixed questions deliver complementary visual forms using different suitable tools where available. A new colour, layout direction or export format does not change the lesson.
4. Run `python3 "$S/scripts/visual_review.py" visual-plan.json` on the plan, after each batch and with `--check-files` on delivery. S is the absolute folder containing this SKILL.md. Resolve repetition by revisiting the reader task before scaling. If the user requires a single format or local tools are limited, respect that constraint and use timelines, matrices, annotated code or before/after panels in the allowed format. Explain any remaining concentration. Never invent figures or data to meet a count.
5. In audit mode use existing records or reconstruct the inventory in memory. Report missing records, unreviewed pages and gaps without modifying the handbook. For a small targeted edit preserve useful existing figures. Avoid unrelated conversions.

## Compose the learning path

Start with a domain overview. Link to repository responsibilities, components, an execution trace, then implementation evidence and measurements where useful. Give each page a parent link and a meaningful next question. Split busy figures by journey or boundary and keep the same landmark nodes across zoom levels. Preserve canonical ownership when one repository spans domains.

Use [the visual guide](references/visual-guide.md) for tool recipes, styling and an example. For Illustrastra always use [the embedded runner](./bundled/illustrastra/scripts/draw.py) and its adjacent guide, even when another copy exists. For other tools read only the selected specialist's SKILL.md. Resolve specialists relative to the active skill's parent or an explicitly available local skill directory. If only the CLI is available, use it directly with the visual guide. Resolve every helper relative to the directory containing this SKILL.md, even in a multi-root VS Code workspace. In Copilot use terminal commands with explicit checkout paths, Markdown links and adjacent SVGs visible in Markdown Preview. Do not assume Codex, its settings, or its skill paths exist. Use local files, direct CLI processes and in-process libraries only. No MCP tools, servers, adapters, hosted renderers or network services, even when specialist instructions suggest them. Use local shell/file operations for authoring, tests and inspection. For browser checks use an available local headless browser in an isolated profile with networking off, or inspect exported files and mark interactive checks outstanding. No runtime downloads, remote fonts, CDN imports or auto-fetching launchers. Inspect dependencies before executing project code. Keep private material off hosted renderers. Never install or change dependencies during a documentation run. If a tool is missing, use the documented fallback and report it.

| Reader question | Candidate, subject to the plan |
|---|---|
| Which systems own this capability? | D2, d2-diagrams |
| What happens next, including failures? | Actor timeline, numbered swimlanes, or Mermaid when allowed |
| What depends on this module? | Graphviz, graphviz |
| What mental model helps me change it? | Excalidraw, excalidraw-diagram |
| How do measured outcomes compare? | Vega-Lite, [scripts/chart.mjs](./scripts/chart.mjs) |
| What is arranged in memory or space? | [Bundled Illustrastra](./bundled/illustrastra/GUIDE.md) |
| What changes if I vary an input? | Visualize, visualize |
| How does work move through a queue? | Isogram, isogram |
| Why does this calculation work? | Manim, manimce-best-practices |

Use one clear treatment per question. Reuse conventions across equivalent questions and reconsider the form when the learning task changes. Prefer static pages with optional progressive interaction. Keep animation purposeful, user-controlled and accompanied by a still and a text equivalent.

## Review and deliver

Render and inspect at actual reading width. Trace each arrow against the evidence register. Check labels, contrast, clipping, links, keyboard operation, reduced motion and static fallbacks. Follow one path from overview to code and back. Keep editable sources beside outputs. Preserve manual edits and report anything unrendered or unverified. Record only individually reviewed views, then rerun the check. Report the actual tools and forms used by domain, their teaching roles, exclusions, fallbacks and unresolved review flags. Summarise changed pages, coverage by domain, affected downstream views, unresolved evidence and next review triggers. Never claim complete coverage from a clean fingerprint check.
